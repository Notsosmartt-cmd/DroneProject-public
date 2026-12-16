"""After a stop of the PC: files of the project changed in the last hours that are empty of content or cannot be read.

    python -I tools/crash_damage.py [HOURS]        (default 3) lists zeroed files, broken JSON and broken pictures; changes nothing
"""
import json
import os
import sys
import time

hours = float(sys.argv[1]) if len(sys.argv) > 1 else 3
root, now, bad, seen = os.path.dirname(os.path.dirname(os.path.abspath(__file__))), time.time(), 0, 0
for r, ds, fs in os.walk(root):
    ds[:] = [d for d in ds if d not in (".venv", "node_modules")]
    for f in fs:
        p = os.path.join(r, f)
        try:
            s = os.stat(p)
            if now - s.st_mtime > hours * 3600 or s.st_size == 0:
                continue
            b = open(p, "rb").read()
        except OSError:                       # links PX4 made inside WSL
            continue
        seen += 1
        why = ""
        if b.count(0) == len(b):
            why = "zeroed"
        elif f.endswith(".json"):
            try:
                json.loads(b)
            except ValueError:
                why = "broken JSON"
        elif f.endswith((".md", ".py", ".sh", ".csv")) and b"\0" in b:
            why = "holds zeros"
        elif f.endswith(".png") and b[-8:] != b"IEND\xaeB`\x82":
            why = "picture cut short"
        if why:
            bad += 1
            print(f"{why:18s}{time.strftime('%H:%M:%S', time.localtime(s.st_mtime))}  {os.path.relpath(p, root)}")
print(f"{bad} damaged of {seen} files changed in the last {hours:g} h")
