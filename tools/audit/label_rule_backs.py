"""Audit check (2026-12-08): does the label rule give the same plain blue back two different labels?

The rule in prepare_v3.py (label_of) calls the target "can't tell" when its print is too small to read, but calls anyone
else "not target" whenever enough of the top is in view, without asking whether a print could have been read there.
From behind, the target and a look-alike in the same cloth show about the same thing. This script counts the labels of
version 3.1 batch a by who the person is and which way they face, and what the saved version 3.1 classifier answers for
each group on the test split. Read-only.

    python -I tools/audit/label_rule_backs.py
"""
import csv
import os
import statistics
from collections import Counter
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")
import numpy as np
from ultralytics import YOLO

REPO = Path(__file__).resolve().parents[2]
SR = REPO / "sim" / "shirt_render"
V31 = SR / "synthetic_data" / "v3.1_2026-12-04_fixed_weather" / "batches" / "a" / "crops"
GROUPS = ("TARGET", "blue_long_exact", "blue_long", "navy_long", "blue_short", "color")
NAMES = {"TARGET": "the target", "blue_long_exact": "same cloth, no print", "blue_long": "plain blue long sleeves",
         "navy_long": "navy long sleeves", "blue_short": "blue short sleeves", "color": "other colours"}
LABELS = ("target", "cant_tell", "not_target")


def view(r):
    h = abs(float(r["heading_to_camera_deg"]))
    return "front" if h < 60 else "side" if h < 120 else "back"


def group(r):
    return "TARGET" if r["target"] == "True" else r["role"]


rows = [r for r in csv.DictReader(open(V31 / "index.csv")) if r["file"]]
for split in ("train", "val", "test"):
    part = [r for r in rows if r["split"] == split]
    c = Counter((group(r), view(r), r["label"]) for r in part)
    print(f"== {split}: rule labels by person and view (target / can't tell / not target)")
    for g in GROUPS:
        cells = "  ".join(f"{v} {c[(g, v, 'target')]:3d}/{c[(g, v, 'cant_tell')]:3d}/{c[(g, v, 'not_target')]:3d}" for v in ("front", "side", "back"))
        print(f"   {NAMES[g]:24s} {cells}")
    blue_back = [r for r in part if view(r) == "back" and group(r) in ("TARGET", "blue_long_exact", "blue_long")]
    lab = Counter(r["label"] for r in blue_back)
    print(f"   blue long-sleeve backs (target, same cloth, plain blue): {len(blue_back)} crops -> "
          + ", ".join(f"{l} {lab[l]} ({lab[l] / len(blue_back):.0%})" for l in LABELS))
    for g in ("TARGET", "blue_long_exact"):
        b = [r for r in part if view(r) == "back" and group(r) == g]
        print(f"   {NAMES[g]:24s} backs: print-bearing area at 128 px, median {statistics.median(float(r['area_128']) for r in b):.0f} px; "
              f"readable print, median {statistics.median(float(r['print_128']) for r in b):.1f} px (the rule needs 30)")

print("== the target, all splits: label by heading from the camera (0 = facing it); the rule needs 30 px of readable print")
targets = [r for r in rows if r["target"] == "True"]
for lo in range(0, 180, 15):
    b = [r for r in targets if lo <= abs(float(r["heading_to_camera_deg"])) < lo + 15]
    c = Counter(r["label"] for r in b)
    print(f"   {lo:3d}-{lo + 15:3d} deg  n={len(b):3d}  target {c['target']:3d}  can't tell {c['cant_tell']:3d}  "
          f"print at 128 px, median {statistics.median(float(r['print_128']) for r in b):5.1f} px")

model = YOLO(str(SR / "runs" / "cls_v3.1_a" / "cls" / "weights" / "best.pt"))
test = [r for r in rows if r["split"] == "test"]
top = []
for s in range(0, len(test), 256):
    for res in model.predict([str(V31 / "test" / x["label"] / x["file"]) for x in test[s:s + 256]], imgsz=128, device=0, verbose=False):
        top.append(res.names[int(res.probs.top1)])
print("== test: the saved version 3.1 model's top label for back views (target / can't tell / not target)")
for g in GROUPS:
    k = [t for t, r in zip(top, test) if view(r) == "back" and group(r) == g]
    c = Counter(k)
    print(f"   {NAMES[g]:24s} n={len(k):3d}  {c['target']:3d}/{c['cant_tell']:3d}/{c['not_target']:3d}")
