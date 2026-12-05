"""Person test set from the reviewed labels of one shirt video: every labelled frame, scaled to the benchmark clip's size.

    python -I make_person_testset.py <target_shirt_2026-12-03 folder> <out_dir> [--video v2416] [--width 720]

Writes <out_dir>/images/*.jpg and <out_dir>/gt.json: {frame: {"status": target|missed|out_of_view|background,
"boxes": [[cx, cy, w, h] normalised]}}. 'missed' frames show the wearer but have no box (the 1280 px scan missed them).
"""
import argparse
import csv
import json
from pathlib import Path

import cv2

ap = argparse.ArgumentParser()
ap.add_argument("root")
ap.add_argument("out")
ap.add_argument("--video", default="v2416")
ap.add_argument("--width", type=int, default=720)
a = ap.parse_args()
root, out = Path(a.root), Path(a.out)
(out / "images").mkdir(parents=True, exist_ok=True)
gt = {}
for r in csv.DictReader(open(root / "labels" / "index.csv")):
    if r["video"] != a.video:
        continue
    sub = "background" if r["status"] == "background" else "person_span"
    src = root / "frames" / a.video / sub / r["frame"]
    if not src.exists():
        continue
    img = cv2.imread(str(src))
    h, w = img.shape[:2]
    img = cv2.resize(img, (a.width, round(h * a.width / w)), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(out / "images" / r["frame"]), img, [cv2.IMWRITE_JPEG_QUALITY, 95])
    boxes = []
    lab = root / "labels" / "yolo" / (Path(r["frame"]).stem + ".txt")
    if lab.exists():
        boxes = [[float(v) for v in line.split()[1:5]] for line in lab.read_text().splitlines() if line.strip()]
    gt[r["frame"]] = {"status": r["status"], "boxes": boxes}
(out / "gt.json").write_text(json.dumps(gt))
counts = {}
for v in gt.values():
    counts[v["status"]] = counts.get(v["status"], 0) + 1
print(len(gt), "frames", counts)
