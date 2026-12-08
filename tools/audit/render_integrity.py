"""Audit check (2026-12-08): every rendered still, identification image and video-test frame opens, and a sample of
them is not a flat image (damage from the PC crashes during rendering). Read-only.

    python -I tools/audit/render_integrity.py
"""
import json
from pathlib import Path
from PIL import Image
import numpy as np
root = Path(__file__).resolve().parents[2] / "sim" / "shirt_render" / "synthetic_data"
bad, n = [], 0
def check(p, blank_ok=False):
    global n
    n += 1
    try:
        if p.stat().st_size < 1000:
            bad.append((str(p), "tiny file")); return
        with Image.open(p) as im:
            im.verify()
        if not blank_ok and n % 25 == 0:               # decode a sample fully and test for a flat image
            a = np.asarray(Image.open(p).convert("L"))
            if a.std() < 1.0:
                bad.append((str(p), "flat image"))
    except Exception as e:
        bad.append((str(p), repr(e)[:80]))
b = root / "v3.1_2026-12-04_fixed_weather" / "batches" / "a" / "frames"
stills = ids = 0
for scene in sorted(b.iterdir()):
    meta = json.loads((scene / "meta.json").read_text())
    for m in meta["images"]:
        s, i = scene / f"{m['file']}.png", scene / f"id_{m['file'][6:]}.png"
        for p, ok in ((s, False), (i, True)):
            if not p.exists():
                bad.append((str(p), "missing"))
            else:
                check(p, ok)
        stills += 1
print("v3.1 batch a: stills in meta", stills)
v = root / "videotest_v1_2026-12-05_first_set" / "clips"
frames = 0
for clip in sorted(v.iterdir()):
    t = json.loads((clip / "truth.json").read_text())
    k = len(t["frames"])
    frames += k
    for f in range(k):
        for p, ok in ((clip / "frames" / f"frame_{f:05d}.png", False), (clip / "id" / f"id_{f:05d}.png", True)):
            if not p.exists():
                bad.append((str(p), "missing"))
            else:
                check(p, ok)
print("video test set 1: frames in truth", frames)
print("files checked", n, "| problems", len(bad))
for x in bad[:40]:
    print("  ", x)
