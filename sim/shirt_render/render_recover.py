"""Finish the classifier renders after one copy crashed, retrying any copy that fails.

    python render_recover.py

Starts at once beside the still-running part0. A second worker joins when part0 is done.
A failed job keeps what it saved (meta.json is written every 100 scenes) and the rest is
rendered into a new folder with a new seed.
"""
import json
import subprocess
import threading
import time
from collections import deque
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "train_data"
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
queue = deque([("part2", 303, 1800), ("test", 909, 400), ("test2", 910, 400)])
lock, start = threading.Lock(), time.time()
failures = []


def render(name, seed, count):
    out = DATA / name
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "log.txt", "w") as log:
        return subprocess.run([BLENDER, "--background", "--python-exit-code", "1", "--python", str(HERE / "walk_scene.py"), "--",
                               "--stills", str(count), "--frames", "0", "--seed", str(seed), "--out", f"train_data/{name}"],
                              stdout=log, stderr=subprocess.STDOUT, cwd=HERE).returncode


def worker():
    while True:
        with lock:
            if not queue or len(failures) > 4:
                return
            name, seed, count = queue.popleft()
        code = render(name, seed, count)
        meta = DATA / name / "meta.json"
        saved = len(json.loads(meta.read_text())["images"]) if meta.exists() else 0
        print(f"{name}: exit {code}, {saved} of {count} saved, {time.time() - start:.0f} s", flush=True)
        if code:
            with lock:
                failures.append(name)
                if count - saved > 0:
                    queue.appendleft((f"{name}r", seed + 1000, count - saved))


def part0_running():
    log = DATA / "part0" / "log.txt"
    fresh = time.time() - log.stat().st_mtime < 120
    return fresh and not any(line.startswith("DONE") for line in open(log, errors="ignore"))


first = threading.Thread(target=worker)
first.start()
while part0_running() and first.is_alive():
    time.sleep(10)
saved = len(json.loads((DATA / "part0" / "meta.json").read_text())["images"])
print(f"part0 finished or stopped with {saved} of 3300 saved", flush=True)
if saved < 3300:
    with lock:
        queue.appendleft(("part0r", 1101, 3300 - saved))
second = threading.Thread(target=worker)
second.start()
first.join()
second.join()
worker()                                    # anything a failure put back after the others stopped
print(f"RECOVERY DONE in {time.time() - start:.0f} s, failures: {failures}", flush=True)
