"""Score the solo test grids (env_grid.py) with the person detector, the shirt classifier and the colour check.

    python grid_score.py CLASSIFIER EVAL_JSON DETECTOR ENVIRONMENTS_DIR OUT_DIR [--grid grid]

For each grid image: the stock detector (1280 input, batches of 16) finds people; the box that best overlaps the
true box (IoU over 0.3) is the person, cut and padded to a square as real_label.py does; the classifier and colour check
score it with the thresholds in EVAL_JSON. A miss is counted when no box overlaps. Writes OUT_DIR/grid_scores.json
(every image, and tallies by scene, light, distance and view) and OUT_DIR/grid_map.png: per scene a block of rows
(distance x light) by columns (heading, 0 = facing the camera, 180 = back): green accepted, red rejected, grey missed.
"""
import json
import os
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import cv2
import numpy as np
from ultralytics import YOLO

from effects import square
from eval_classifier import classifier_scores, colour_score

POOL = ThreadPoolExecutor(os.cpu_count() or 4)


def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x1 - x0) * max(0, y1 - y0)
    return inter / max(1e-6, (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def main():
    argv = sys.argv[1:]
    grid = "grid"
    if "--grid" in argv:
        k = argv.index("--grid")
        grid = argv[k + 1]
        del argv[k:k + 2]
    classifier, thresholds = YOLO(argv[0]), {k: v["threshold"] for k, v in json.loads(Path(argv[1]).read_text()).items()}
    detector, envs, out = YOLO(argv[2]), Path(argv[3]), Path(argv[4])
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for meta_file in sorted(envs.glob(f"*/{grid}/meta.json")):
        meta = json.loads(meta_file.read_text())
        folder = meta_file.parent
        images = list(POOL.map(lambda m: cv2.imread(str(folder / f"{m['file']}.png")), meta["images"]))
        crops, which = [], []
        for start in range(0, len(images), 16):
            for j, r in enumerate(detector.predict(images[start:start + 16], imgsz=1280, conf=0.25, classes=[0], verbose=False)):
                m = meta["images"][start + j]
                boxes = r.boxes.xyxy.cpu().numpy() if len(r.boxes) else np.zeros((0, 4))
                best = max(range(len(boxes)), key=lambda q: iou(boxes[q], m["box"]), default=None)
                row = {"scene": meta["scene"], **{k: m[k] for k in ("file", "light", "sky", "distance_m", "heading", "view", "visible")},
                       "box_h_px": round(m["box"][3] - m["box"][1], 1),
                       "detected": bool(best is not None and iou(boxes[best], m["box"]) > 0.3)}
                if row["detected"]:
                    x0, y0, x1, y1 = boxes[best].astype(int)
                    crops.append(square(images[start + j][max(0, y0):y1, max(0, x0):x1]))
                    which.append(len(rows))
                rows.append(row)
        if crops:
            cls = classifier_scores(classifier, crops)
            top = [None] * len(crops)
            if len(classifier.names) > 2:            # three labels: also record which label the model picks
                top = [out.names[int(out.probs.top1)] for k in range(0, len(crops), 256)
                       for out in classifier.predict(crops[k:k + 256], imgsz=128, device=0, verbose=False)]
            for i, c, s, t in zip(which, crops, cls, top):
                rows[i]["classifier"] = round(float(s), 3)
                if t:
                    rows[i]["top_label"] = t
                rows[i]["accepted"] = bool(s >= thresholds["classifier"])
                rows[i]["colour_ok"] = bool(colour_score(c) >= thresholds["colour check"])
        print("SCORED", meta["scene"], len(meta["images"]), flush=True)

    def tally(key):
        groups = defaultdict(list)
        for r in rows:
            groups[key(r)].append(r)
        return {str(k): {"images": len(v), "detected": round(sum(r["detected"] for r in v) / len(v), 3),
                         "accepted of detected": round(np.mean([r["accepted"] for r in v if r["detected"]]), 3) if any(r["detected"] for r in v) else None,
                         "colour ok of detected": round(np.mean([r["colour_ok"] for r in v if r["detected"]]), 3) if any(r["detected"] for r in v) else None}
                for k, v in sorted(groups.items(), key=lambda kv: str(kv[0]))}

    result = {"thresholds": thresholds, "images": len(rows),
              "by scene": tally(lambda r: r["scene"]), "by light": tally(lambda r: r["light"]),
              "by distance": tally(lambda r: r["distance_m"]), "by view": tally(lambda r: r["view"]),
              "by scene and view": tally(lambda r: (r["scene"], r["view"])),
              "by light and view": tally(lambda r: (r["light"], r["view"])), "rows": rows}
    (out / "grid_scores.json").write_text(json.dumps(result, indent=1))

    # map: per scene, rows = distance x light, columns = heading
    cell, blocks = 22, []
    for scene in sorted({r["scene"] for r in rows}):
        sel = [r for r in rows if r["scene"] == scene]
        heads = sorted({r["heading"] for r in sel})
        keys = sorted({(r["distance_m"], r["light"]) for r in sel})
        img = np.full((24 + cell * len(keys), 170 + cell * len(heads), 3), 255, np.uint8)
        cv2.putText(img, scene, (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        for i, (d, light) in enumerate(keys):
            cv2.putText(img, f"{int(d)} m {light}", (4, 24 + cell * i + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
            for j, h in enumerate(heads):
                r = next(x for x in sel if x["distance_m"] == d and x["light"] == light and x["heading"] == h)
                colour = (160, 160, 160) if not r["detected"] else (60, 170, 60) if r["accepted"] else (60, 60, 210)
                cv2.rectangle(img, (170 + cell * j, 24 + cell * i), (170 + cell * j + cell - 2, 24 + cell * i + cell - 2), colour, -1)
        blocks.append(img)
    if blocks:
        width = max(b.shape[1] for b in blocks)
        header = np.full((24, width, 3), 255, np.uint8)
        cv2.putText(header, "columns: heading 0 (front) ... 180 (back) ... 330; green accepted, red rejected, grey missed", (4, 16),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
        cv2.imwrite(str(out / "grid_map.png"), np.vstack([header] + [np.pad(b, ((0, 6), (0, width - b.shape[1]), (0, 0)), constant_values=255) for b in blocks]))
    print(json.dumps({k: v for k, v in result.items() if k not in ("rows", "by scene and view")}, indent=1))


if __name__ == "__main__":
    main()
