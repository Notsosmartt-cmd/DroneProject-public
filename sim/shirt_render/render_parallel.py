"""Render the classifier data with two Blender copies at once, then a separate test set.

    python render_parallel.py

Writes train_data/{part0,part1,test}. Parts use different random seeds.
"""
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
ROUNDS = [[("part0", 101, 3300), ("part1", 202, 3300)], [("test", 909, 800)]]

start = time.time()
for jobs in ROUNDS:
    running = []
    for name, seed, count in jobs:
        out = HERE / "train_data" / name
        out.mkdir(parents=True, exist_ok=True)
        log = open(out / "log.txt", "w")
        running.append((name, subprocess.Popen(
            [BLENDER, "--background", "--python-exit-code", "1", "--python", str(HERE / "walk_scene.py"), "--",
             "--stills", str(count), "--frames", "0", "--seed", str(seed), "--out", f"train_data/{name}"],
            stdout=log, stderr=subprocess.STDOUT, cwd=HERE)))
    for name, process in running:
        process.wait()
        print(name, "exit", process.returncode, f"after {time.time() - start:.0f} s", flush=True)
        if process.returncode:
            raise SystemExit(f"{name} failed, see train_data/{name}/log.txt")
print(f"ALL DONE in {time.time() - start:.0f} s")
