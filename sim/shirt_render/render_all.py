"""Render the classifier data with two Blender copies, retrying any copy that fails.

    python render_all.py

Writes <version>/scenes/{part0,part1} (training) and {test,test2} (held out); see data_paths.py. A failed
job keeps what it saved (meta.json is written every 100 scenes) and the remainder is
rendered into a new folder with a new seed.
"""
import json
import subprocess
import threading
import time
from collections import deque
from pathlib import Path

from data_paths import HERE, SCENES

DATA = SCENES
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
COPIES = 2
queue = deque([("part0", 101, 3300), ("part1", 202, 3300), ("test", 909, 400), ("test2", 910, 400)])
lock, start = threading.Lock(), time.time()
failures = []


def worker():
    while True:
        with lock:
            if not queue or len(failures) > 4:
                return
            name, seed, count = queue.popleft()
        out = DATA / name
        out.mkdir(parents=True, exist_ok=True)
        with open(out / "log.txt", "w") as log:
            code = subprocess.run([BLENDER, "--background", "--python-exit-code", "1", "--python", str(HERE / "walk_scene.py"), "--",
                                   "--stills", str(count), "--frames", "0", "--seed", str(seed), "--out", f"{DATA.relative_to(HERE).as_posix()}/{name}"],
                                  stdout=log, stderr=subprocess.STDOUT, cwd=HERE).returncode
        meta = out / "meta.json"
        saved = len(json.loads(meta.read_text())["images"]) if meta.exists() else 0
        print(f"{name}: exit {code}, {saved} of {count} saved, {time.time() - start:.0f} s", flush=True)
        if code:
            with lock:
                failures.append(name)
                if count > saved:
                    queue.appendleft((f"{name}r", seed + 1000, count - saved))


threads = [threading.Thread(target=worker) for _ in range(COPIES)]
for t in threads:
    t.start()
for t in threads:
    t.join()
worker()
print(f"RENDER DONE in {time.time() - start:.0f} s, failures: {failures}", flush=True)
if queue:
    raise SystemExit("jobs left over after repeated failures")
