"""Score the shirt classifier and the colour check on reviewed crops from real footage (targets found only).

    python real_score.py WEIGHTS EVAL_JSON DATA_DIR [TAG]

WEIGHTS: classifier best.pt. EVAL_JSON: that model's shirt_eval.json, for the thresholds chosen on rendered
validation crops (not tuned here). DATA_DIR: holds labels/index.csv and labels/crops/target from real_label.py.
Every crop is the wearer, so the only figure is the share accepted. Crops with no shirt in the box are left out.
Each crop is scored as filmed, and again shrunk so the person is 110 px tall (the shortest tenth of the rendered
training crops), which is closer to what a drone camera sees at range.
Optional DATA_DIR/views.csv (crop, view) adds rates by view. Writes DATA_DIR/scores/real_eval{TAG}.json,
per_crop{TAG}.csv and a sheet of the crops each method rejected.
"""
import csv
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import cv2
import numpy as np
from ultralytics import YOLO

from effects import square
from eval_classifier import classifier_scores, colour_score

SMALL_PX = 110


def unpad(im, fill=114):
    keep = np.any(np.abs(im.astype(int) - fill) > 6, axis=2)
    cols, rows = np.flatnonzero(keep.mean(0) > 0.5), np.flatnonzero(keep.mean(1) > 0.2)
    return im[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1] if len(cols) and len(rows) else im


def shrink(im):
    person = unpad(im)
    k = SMALL_PX / person.shape[0]
    if k >= 1:
        return im
    small = cv2.resize(person, (max(1, round(person.shape[1] * k)), SMALL_PX), interpolation=cv2.INTER_AREA)
    return square(small)


def rate(said, mask):
    return [round(float(said[mask].mean()), 3), int(mask.sum())] if mask.any() else None


def main():
    weights, eval_json, data = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]).resolve()
    tag = sys.argv[4] if len(sys.argv) > 4 else ""
    thresholds = {k: v["threshold"] for k, v in json.loads(eval_json.read_text()).items()}
    rows = [r for r in csv.DictReader(open(data / "labels" / "index.csv")) if r["status"] == "target" and r["shirt_in_box"] == "1"]
    images = [cv2.imread(str(data / "labels" / "crops" / "target" / r["crop"])) for r in rows]
    model = YOLO(weights)
    video = np.array([r["video"] for r in rows])
    edge = np.array([r["touches_edge"] == "1" for r in rows])
    views_file = data / "views.csv"   # optional, by hand: crop, view (front: print in view; back; side; bent)
    views = {r["crop"]: r["view"] for r in csv.DictReader(open(views_file))} if views_file.exists() else {}
    view = np.array([views.get(r["crop"], "") for r in rows])
    result = {"crops": len(rows), "thresholds": thresholds, "small_px": SMALL_PX, "weights": str(weights)}
    misses, per_crop = [], {r["crop"]: {"crop": r["crop"], "video": r["video"], "t_s": r["t_s"], "view": v} for r, v in zip(rows, view)}
    for size, ims in (("as filmed", images), (f"shrunk to {SMALL_PX} px tall", [shrink(i) for i in images])):
        scores = {"classifier": classifier_scores(model, ims), "colour check": np.array([colour_score(i) for i in ims])}
        for name, s in scores.items():
            said = s >= thresholds[name]
            result[f"{name}, {size}"] = {
                "target found": rate(said, np.ones(len(rows), bool)),
                "IMG_2415 (side yard, clear glass)": rate(said, video == "v2415"),
                "IMG_2416 (front yard, hazy glass)": rate(said, video == "v2416"),
                "whole person in frame": rate(said, ~edge),
                "cut by the frame edge": rate(said, edge),
                "median score": round(float(np.median(s)), 3),
            }
            for v in sorted(set(view) - {""}):
                result[f"{name}, {size}"][f"view: {v}"] = rate(said, view == v)
            for r, x in zip(rows, s):
                per_crop[r["crop"]][f"{name}, {size}"] = round(float(x), 4)
            if size == "as filmed":
                misses += [(name, r, float(x), im) for r, x, ok, im in zip(rows, s, said, ims) if not ok]
    out = data / "scores"
    out.mkdir(exist_ok=True)
    (out / f"real_eval{tag}.json").write_text(json.dumps(result, indent=1))
    table = list(per_crop.values())
    with open(out / f"per_crop{tag}.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(table)
    print(json.dumps(result, indent=1))
    tiles = []
    for name, r, x, im in misses[:96]:
        t = cv2.resize(im, (160, 160))
        cv2.rectangle(t, (0, 0), (159, 30), (0, 0, 0), -1)
        cv2.putText(t, f"{'cls' if name == 'classifier' else 'col'} {x:.2f}", (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        cv2.putText(t, f"{r['video'][1:]} {float(r['t_s']):.1f}s", (3, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        tiles.append(t)
    if tiles:
        while len(tiles) % 12:
            tiles.append(np.zeros((160, 160, 3), np.uint8))
        cv2.imwrite(str(out / f"rejected{tag}.jpg"), np.vstack([np.hstack(tiles[i:i + 12]) for i in range(0, len(tiles), 12)]))


if __name__ == "__main__":
    main()
