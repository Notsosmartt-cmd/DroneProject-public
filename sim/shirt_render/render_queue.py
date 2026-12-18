"""Render a version 3 batch with several Blender processes at once, in short chunks (no change to what is rendered).

    python render_queue.py BATCH_DIR SCENE:STILLS:SEED [SCENE:STILLS:SEED ...] [--chunk 20] [--workers 3] [--hip-workers 0] [--hip-skip winter_forest,grassland] [--hip-prefer city_day,...] [--min-free-gb 0] [--pin]
                           [--gen "--weather mix --camera --no-target 0.25"] [--stall 15]

--gen passes generator options to every env_render.py run (they must stay the same for a whole batch; the batch's
batch.json records them). --pin puts each Blender process on its own performance core (i9-13900K logical processors
0, 2, ... 14) at above-normal priority; core placement does not change the images (docs/RENDER_SPEED_PLAN.md step 1).

For each scene it finds the still numbers not yet recorded (meta.json plus meta_part_*.json, env_render.py) and cuts them
into runs of at most --chunk consecutive stills. Each run is one Blender process (env_render.py --start N --stills K
--seed SEED), so a process lives for minutes, not hours: Blender's memory grows over a long run and crashed batch `a`
twice. Runs go heaviest scene first. A new process starts only while there is room: more than MORE_FREE_GB of free memory, 18 GB
of commit headroom and 4 GB of free video memory, and not within 45 s of the last start (a new process takes that long
to reach full size). A run that exits with an error is queued again (it skips the stills it finished), at most 3 times.
Logs: BATCH_DIR/logs/<scene>_<start>.txt.

A run whose log has not grown for --stall minutes (default 15) is stopped and treated like a crash. Blender writes a log
line after every render (several per still, at most about 2 minutes apart in the heaviest scene), so a quiet log means a
frozen process: on 2026-12-05 one City run hung inside its first exposure preview for 10 hours, using one core, until it
was stopped by hand.

Why not one long process per scene, one scene after another: most of each still's time is single-core work (finding a
camera spot by ray casts in Python, Cycles copying the scene to the card), so one process keeps one core and the
graphics card mostly idle.
"""
import ctypes
import json
import os
import shlex
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
ENVS = HERE.parent / "environments"
HEAVY = ["grassland", "grass_trees", "winter_forest", "summer_garden", "city_day", "pine_ridge", "desert_highway"]
SCENE_FILE = {"yard": "grass_trees", "yard_test": "grass_trees", "woodland": "grass_trees",   # composed places (env_compose_v32.py)
              "street": "grass_trees", "street_test": "grass_trees", "woodland_test": "grass_trees"}   # (env_compose_v33.py)


# a second process starts only with this much free: a grass-heavy place grows to about 10 GB, and two of them beside other work ran the PC
# under the 10 GB stop within minutes (2026-12-18; 12 until then)
MORE_FREE_GB = 21
# with less than this free on the card a place spills into the PC's memory: City reached 16 GB there with 5.6 GB of video memory free (2026-12-18).
# Such a place is left for later while another one fits; with nothing else to do it runs all the same
NEEDS_VIDEO_GB = {"city_day": 9, "summer_garden": 9, "winter_forest": 9, "grassland": 9}
MORE_VIDEO_GB = 9            # and no second process beside the first with less: two spilled together on 2026-12-18 (16.8 GB for one of them)


class MemoryStatus(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong), ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong), ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong), ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def room():
    m = MemoryStatus()
    m.dwLength = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    try:
        vram = int(subprocess.run(["nvidia-smi", "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
                                  capture_output=True, text=True, timeout=20).stdout.split()[0]) / 1024
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        vram = 0.0
    return m.ullAvailPhys / 2**30, m.ullAvailPageFile / 2**30, vram


def simulator_running():
    """True while Gazebo runs in WSL. Gazebo draws on the AMD card (sim/gazebo/run_sim.sh), so the queue starts no AMD render
    process beside it (2026-12-09: a Gazebo server crashed in the card's driver while a render shared the card)."""
    try:
        out = subprocess.run(["wsl.exe", "-d", "Ubuntu-24.04", "--", "pgrep", "-f", "gz sim (--verbose|-s|-g)"],
                             capture_output=True, timeout=20).stdout
        return bool(out.replace(bytes(1), b"").strip())
    except (OSError, subprocess.TimeoutExpired):
        return False


def recorded(folder):
    files = set()
    for f in [folder / "meta.json", *folder.glob("meta_part_*.json")]:
        if f.exists():
            try:
                files |= {m["file"] for m in json.loads(f.read_text())["images"]}
            except (OSError, ValueError):
                pass
    return files


def jobs(batch, plan, chunk):
    out = []
    for scene, stills, seed in plan:
        have = recorded(batch / "frames" / scene)
        missing = [i for i in range(stills) if f"still_{i:04d}" not in have]
        run = []
        for i in missing:
            if run and (i != run[-1] + 1 or len(run) == chunk):
                out.append((scene, run[0], len(run), seed))
                run = []
            run.append(i)
        if run:
            out.append((scene, run[0], len(run), seed))
    return sorted(out, key=lambda j: (HEAVY.index(j[0]) if j[0] in HEAVY else 99, j[1]))


def main():
    argv = sys.argv[1:]
    opts = {"--chunk": 20, "--workers": 3, "--stall": 15, "--hip-workers": 0, "--min-free-gb": 0}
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
    # --hip-workers N (added 2026-12-09): N more Blender processes on the AMD RX 6700 XT (Cycles HIP, SHIRT_RENDER_DEVICE=HIP),
    # beside --workers on the RTX card; --hip-skip a,b keeps heavy places off its 12 GB (default: Winter Forest, Grassland)
    hip_skip = {"winter_forest", "grassland"}
    if "--hip-skip" in argv:
        i = argv.index("--hip-skip")
        hip_skip = set(filter(None, argv[i + 1].split(",")))
        del argv[i:i + 2]
    # --hip-prefer a,b: the AMD card takes these places first and the RTX card leaves them to it while others remain
    # (the AMD card matches the RTX card where there is no dense grass and is about half as fast in grass)
    hip_prefer = set()
    if "--hip-prefer" in argv:
        i = argv.index("--hip-prefer")
        hip_prefer = set(filter(None, argv[i + 1].split(",")))
        del argv[i:i + 2]
    pin = "--pin" in argv
    argv = [a for a in argv if a != "--pin"]
    free_cores = list(range(0, 16, 2))
    busy = {}
    batch = Path(argv[0]).resolve()
    plan = [(s.split(":")[0], int(s.split(":")[1]), int(s.split(":")[2])) for s in argv[1:]]
    queue = [(*j, 0) for j in jobs(batch, plan, opts["--chunk"])]
    print(f"{len(queue)} runs, {sum(j[2] for j in queue)} stills", flush=True)
    (batch / "logs").mkdir(exist_ok=True)
    running, last_start, hip_of = [], 0.0, {}
    low = 0
    while queue or running:
        # --min-free-gb N (added 2026-12-09): stop every process and end the queue when Windows has had under N GB of
        # memory free for 15 s (other work on this PC shares the memory; a squeeze took WSL down on 2026-12-09).
        # Stills already recorded stay; the same command resumes the rest.
        if opts["--min-free-gb"] and running:
            low = low + 1 if room()[0] < opts["--min-free-gb"] else 0
            if low >= 3:
                for p, job in running:
                    p.kill()
                print(f"{time.strftime('%H:%M')} under {opts['--min-free-gb']} GB of memory free: stopped {len(running)} process(es), "
                      f"{len(queue)} run(s) not started", flush=True)
                print("STOPPED LOW MEMORY", flush=True)
                sys.exit(3)   # not 0: the batch is not finished (problem P5; until 2026-12-11 this ended as if done)
        for p, job in running[:]:
            log_path = batch / "logs" / f"{job[0]}_{job[1]:04d}.txt"
            if p.poll() is None and time.time() - log_path.stat().st_mtime > opts["--stall"] * 60:
                print(f"{time.strftime('%H:%M')} {job[0]} {job[1]}+{job[2]} log quiet {opts['--stall']} min, stopping it",
                      flush=True)
                p.kill()
                p.wait()
            if p.poll() is not None:
                running.remove((p, job))
                if p.pid in busy:
                    free_cores.append(busy.pop(p.pid))
                scene, start, n, seed, tries = job
                left = [i for i in range(start, start + n) if f"still_{i:04d}" not in recorded(batch / "frames" / scene)]
                print(f"{time.strftime('%H:%M')} {scene} {start}+{n} exit {p.returncode}, {len(left)} left", flush=True)
                if left and tries < 3:
                    queue.append((scene, left[0], left[-1] - left[0] + 1, seed, tries + 1))
        n_hip = sum(1 for p, j in running if hip_of.get(p.pid))
        n_rtx = len(running) - n_hip
        pick = None
        if queue and time.time() - last_start > 45 and (n_rtx < opts["--workers"] or n_hip < opts["--hip-workers"]):
            free, commit, vram = room()
            if n_hip < opts["--hip-workers"] and (not running or (free > MORE_FREE_GB and commit > 18)) and not simulator_running():
                k = next((k for k, j in enumerate(queue) if j[0] in hip_prefer), None)
                if k is None:
                    k = next((k for k, j in enumerate(queue) if j[0] not in hip_skip), None)
                if k is not None:
                    pick = (k, True)
            if pick is None and n_rtx < opts["--workers"] and (not running or (free > MORE_FREE_GB and commit > 18 and vram > MORE_VIDEO_GB)):
                fits = [k for k, j in enumerate(queue) if vram >= NEEDS_VIDEO_GB.get(j[0], 0)] or list(range(len(queue)))
                k = next((k for k in fits if queue[k][0] not in hip_prefer), fits[0]) if opts["--hip-workers"] else fits[0]
                pick = (k, False)
        if (pick is None and not running and queue and opts["--workers"] == 0
                and all(j[0] in hip_skip for j in queue)):
            print("only places kept off the AMD card are left and --workers is 0: " + ", ".join(sorted({j[0] for j in queue})), flush=True)
            break
        if pick is not None:
                k, on_hip = pick
                scene, start, n, seed, tries = queue.pop(k)
                log = open(batch / "logs" / f"{scene}_{start:04d}.txt", "a")
                cmd = [BLENDER, "--background", "--disable-autoexec", str(ENVS / SCENE_FILE.get(scene, scene) / "scene.blend"), "--python",
                       str(HERE / "env_render.py"), "--", "--batch", str(batch), "--start", str(start), "--stills", str(n),
                       "--seed", str(seed), *(["--scene", scene] if scene in SCENE_FILE else []), *gen]
                log.write("# render_queue: " + " ".join(cmd) + "\n")
                log.flush()
                # the AMD process renders with HIP-RT (the card's ray-tracing hardware): 10-35% faster in tree places and no
                # further from the RTX card's images than plain HIP is (tested 2026-12-09, hiprt_test.sh); SHIRT_HIPRT=0 in
                # the queue's own environment turns it off
                env = dict(os.environ, SHIRT_RENDER_DEVICE="HIP", SHIRT_HIPRT=os.environ.get("SHIRT_HIPRT", "1")) if on_hip else None
                log.write("# device: " + ("HIP (RX 6700 XT)" if on_hip else "OPTIX (RTX 5060 Ti)") + chr(10))
                log.flush()
                proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=HERE, env=env)
                hip_of[proc.pid] = on_hip
                if pin and free_cores:
                    core = free_cores.pop(0)
                    busy[proc.pid] = core
                    try:
                        import psutil
                        ps = psutil.Process(proc.pid)
                        ps.cpu_affinity([core])
                        ps.nice(psutil.ABOVE_NORMAL_PRIORITY_CLASS)
                    except Exception as e:                  # pinning is only for speed
                        print("pin failed:", e, flush=True)
                running.append((proc, (scene, start, n, seed, tries)))
                last_start = time.time()
                print(f"{time.strftime('%H:%M')} start {scene} {start}+{n}{' on HIP' if on_hip else ''} (running {len(running)}; free {free:.0f} GB, "
                      f"commit {commit:.0f} GB, video {vram:.1f} GB)", flush=True)
        time.sleep(5)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
