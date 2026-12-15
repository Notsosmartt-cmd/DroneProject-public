"""Render video test clips with several Blender processes, each a short frame range (docs/VIDEO_TEST_PLAN.md, step 4).

    python video_queue.py SET_DIR SCENARIO.json [SCENARIO.json ...] [--chunk 60] [--workers 3] [--stall 15]
                          [--gen "--samples 32 --shutter 0.15"] [--hip-workers 1 --hip-clips a,b]

Per clip: runs env_video.py --plan if clips/<clip>/plan.json is missing (up to 4 tries; plans run one at a time), then queues the frames not yet recorded
(truth_part_*.json plus the frame and identification images) in ranges of --chunk frames, and when every frame is there runs
video_finish.py. A run that exits with an error is queued again (it skips finished frames), at most 3 times; a run whose
log has been quiet for --stall minutes is stopped and treated as a crash (render_queue.py does the same for stills).
A new process starts only with at least 12 GB of free memory and 4 GB of free video memory, and not within 45 s of the
last start. Logs: SET_DIR/logs/<clip>_<first>.txt.

--hip-workers N (added 2026-12-10): N more Blender processes on the AMD RX 6700 XT (Cycles HIP-RT), which take only the
clips named in --hip-clips, and the RTX processes leave those clips to them, so every clip comes from one card (the cards'
images differ slightly in foliage, finding 67). No AMD process starts while Gazebo runs (it draws on the AMD card).
"""
import json
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))   # found under `python -I` too (problem P5)
from render_queue import BLENDER, ENVS, HERE, room, simulator_running  # noqa: E402

PLAN_TRIES = 4      # a plan's search is almost all ray casts; Blender crashed there now and then on this PC (2026-12-05)


def frames_done(clip_dir):
    done = set()
    for part in clip_dir.glob("truth_part_*.json"):
        try:
            done |= {r["frame"] for r in json.loads(part.read_text())["frames"]}
        except (OSError, ValueError):
            pass
    return {f for f in done if (clip_dir / "frames" / f"frame_{f:05d}.png").exists() and (clip_dir / "id" / f"id_{f:05d}.png").exists()}


def main():
    argv = sys.argv[1:]
    opts = {"--chunk": 60, "--workers": 3, "--stall": 15, "--hip-workers": 0}
    for k in list(opts):
        if k in argv:
            i = argv.index(k)
            opts[k] = int(argv[i + 1])
            del argv[i:i + 2]
    gen = []
    if "--gen" in argv:
        i = argv.index("--gen")
        gen = shlex.split(argv[i + 1])
        del argv[i:i + 2]
    hip_clips = set()
    if "--hip-clips" in argv:
        i = argv.index("--hip-clips")
        hip_clips = set(filter(None, argv[i + 1].split(",")))
        del argv[i:i + 2]
    vset = Path(argv[0]).resolve()
    (vset / "logs").mkdir(parents=True, exist_ok=True)
    scenarios = [Path(a).resolve() for a in argv[1:]]

    def blender(scn, extra, log_name, on_hip=False):
        s = json.loads(scn.read_text())
        log = open(vset / "logs" / log_name, "a")
        cmd = [BLENDER, "--background", "--disable-autoexec", str(ENVS / s["scene"] / "scene.blend"), "--python",
               str(HERE / "env_video.py"), "--", str(scn), "--set", str(vset), *extra, *gen]
        log.write("# video_queue: " + " ".join(cmd) + "\n")
        log.write("# device: " + ("HIP (RX 6700 XT)" if on_hip else "OPTIX (RTX 5060 Ti)") + "\n")
        log.flush()
        env = dict(os.environ, SHIRT_RENDER_DEVICE="HIP", SHIRT_HIPRT=os.environ.get("SHIRT_HIPRT", "1")) if on_hip else None
        return subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=HERE, env=env), vset / "logs" / log_name

    # plans first, one at a time (each is short)
    for scn in scenarios:
        name = json.loads(scn.read_text())["name"]
        for attempt in range(PLAN_TRIES):
            if (vset / "clips" / name / "plan.json").exists():
                break
            p, _ = blender(scn, ["--plan"], f"{name}_plan.txt")
            p.wait()
            print(f"{time.strftime('%H:%M')} plan {name} exit {p.returncode} (try {attempt + 1})", flush=True)
    queue = []
    for scn in scenarios:
        name = json.loads(scn.read_text())["name"]
        plan_file = vset / "clips" / name / "plan.json"
        if not plan_file.exists():
            print(f"no plan for {name}; skipped", flush=True)
            continue
        n = json.loads(plan_file.read_text())["frames"]
        done = frames_done(vset / "clips" / name)
        missing = [f for f in range(n) if f not in done]
        run = []
        for f in missing:
            if run and (f != run[-1] + 1 or len(run) == opts["--chunk"]):
                queue.append((scn, name, run[0], len(run), 0))
                run = []
            run.append(f)
        if run:
            queue.append((scn, name, run[0], len(run), 0))
    print(f"{len(queue)} runs, {sum(j[3] for j in queue)} frames", flush=True)
    running, last_start = [], 0.0
    while queue or running:
        for p, log_path, job, on_hip in running[:]:
            if p.poll() is None and time.time() - log_path.stat().st_mtime > opts["--stall"] * 60:
                print(f"{time.strftime('%H:%M')} {job[1]} {job[2]}+{job[3]} log quiet {opts['--stall']} min, stopping it", flush=True)
                p.kill()
                p.wait()
            if p.poll() is not None:
                running.remove((p, log_path, job, on_hip))
                scn, name, first, count, tries = job
                done = frames_done(vset / "clips" / name)
                left = [f for f in range(first, first + count) if f not in done]
                print(f"{time.strftime('%H:%M')} {name} {first}+{count} exit {p.returncode}, {len(left)} left", flush=True)
                if left and tries < 3:
                    queue.append((scn, name, left[0], left[-1] - left[0] + 1, tries + 1))
        if queue and time.time() - last_start > 45:
            n_hip = sum(1 for r in running if r[3])
            n_rtx = len(running) - n_hip
            pick = None
            if n_rtx < opts["--workers"]:
                pick = next((k for k, j in enumerate(queue) if j[1] not in hip_clips), None), False
            if (pick is None or pick[0] is None) and n_hip < opts["--hip-workers"] and not simulator_running():
                pick = next((k for k, j in enumerate(queue) if j[1] in hip_clips), None), True
            free, commit, vram = room()
            if pick and pick[0] is not None and (not running or (free > 12 and commit > 18 and (pick[1] or vram > 4))):
                scn, name, first, count, tries = queue.pop(pick[0])
                p, log_path = blender(scn, ["--frames", str(first), str(count)], f"{name}_{first:05d}.txt", on_hip=pick[1])
                running.append((p, log_path, (scn, name, first, count, tries), pick[1]))
                last_start = time.time()
                print(f"{time.strftime('%H:%M')} start {name} {first}+{count} on {'AMD' if pick[1] else 'RTX'} (running {len(running)}; "
                      f"free {free:.0f} GB, video {vram:.1f} GB)", flush=True)
        time.sleep(5)
    for scn in scenarios:
        name = json.loads(scn.read_text())["name"]
        clip = vset / "clips" / name
        if (clip / "plan.json").exists():
            r = subprocess.run([sys.executable, str(HERE / "video_finish.py"), str(clip)], capture_output=True, text=True)
            print(f"{time.strftime('%H:%M')} finish {name}: " + (r.stdout.strip()[:300] or r.stderr.strip()[-300:]), flush=True)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
