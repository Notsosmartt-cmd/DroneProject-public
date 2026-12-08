"""Render a version 3 batch with several Blender processes at once, in short chunks (no change to what is rendered).

    python render_queue.py BATCH_DIR SCENE:STILLS:SEED [SCENE:STILLS:SEED ...] [--chunk 20] [--workers 3] [--pin]
                           [--gen "--weather mix --camera --no-target 0.25"] [--stall 15]

--gen passes generator options to every env_render.py run (they must stay the same for a whole batch; the batch's
batch.json records them). --pin puts each Blender process on its own performance core (i9-13900K logical processors
0, 2, ... 14) at above-normal priority; core placement does not change the images (docs/RENDER_SPEED_PLAN.md step 1).

For each scene it finds the still numbers not yet recorded (meta.json plus meta_part_*.json, env_render.py) and cuts them
into runs of at most --chunk consecutive stills. Each run is one Blender process (env_render.py --start N --stills K
--seed SEED), so a process lives for minutes, not hours: Blender's memory grows over a long run and crashed batch `a`
twice. Runs go heaviest scene first. A new process starts only while there is room: at least 12 GB of free memory, 18 GB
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
import shlex
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
ENVS = HERE.parent / "environments"
HEAVY = ["grassland", "grass_trees", "winter_forest", "summer_garden", "city_day", "pine_ridge", "desert_highway"]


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
    opts = {"--chunk": 20, "--workers": 3, "--stall": 15}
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
    pin = "--pin" in argv
    argv = [a for a in argv if a != "--pin"]
    free_cores = list(range(0, 16, 2))
    busy = {}
    batch = Path(argv[0]).resolve()
    plan = [(s.split(":")[0], int(s.split(":")[1]), int(s.split(":")[2])) for s in argv[1:]]
    queue = [(*j, 0) for j in jobs(batch, plan, opts["--chunk"])]
    print(f"{len(queue)} runs, {sum(j[2] for j in queue)} stills", flush=True)
    (batch / "logs").mkdir(exist_ok=True)
    running, last_start = [], 0.0
    while queue or running:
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
        if queue and len(running) < opts["--workers"] and time.time() - last_start > 45:
            free, commit, vram = room()
            if not running or (free > 12 and commit > 18 and vram > 4):
                scene, start, n, seed, tries = queue.pop(0)
                log = open(batch / "logs" / f"{scene}_{start:04d}.txt", "a")
                cmd = [BLENDER, "--background", "--disable-autoexec", str(ENVS / scene / "scene.blend"), "--python",
                       str(HERE / "env_render.py"), "--", "--batch", str(batch), "--start", str(start), "--stills", str(n),
                       "--seed", str(seed), *gen]
                log.write("# render_queue: " + " ".join(cmd) + "\n")
                log.flush()
                proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=HERE)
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
                print(f"{time.strftime('%H:%M')} start {scene} {start}+{n} (running {len(running)}; free {free:.0f} GB, "
                      f"commit {commit:.0f} GB, video {vram:.1f} GB)", flush=True)
        time.sleep(5)
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
