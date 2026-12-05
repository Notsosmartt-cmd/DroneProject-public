"""Cut version 2's rendered scenes into person crops for auditing only (version 2 is frozen: nothing is written into it).

    python audit_v2_crops.py OUT_DIR DETECTOR [SCENES_DIR PART_GLOB]   (defaults: version 2 scenes, "*"; version 1: .../scenes_7400 "part*")

Reads synthetic_data/v2_2026-12-02_shared_fabric/scenes/<part>/meta.json and raw/still_*.png. As prepare_v3.py does, the
stock person detector (1280 input) finds people in each frame and each detection is matched to a recorded person by box
overlap (IoU >= 0.5; version 2 boxes cover the whole projected body, so heavily hidden people may not match). Labels are
version 2's own: by identity (target / other). A crop whose box is more than 20% covered by other recorded people's boxes
is marked "two people in the crop" (from boxes, not masks, so it over-counts a little). Writes OUT_DIR/crops/train/
{target,other}/*.jpg, OUT_DIR/crops/index.csv and OUT_DIR/summary.json. Version 2 has no test scenes, so everything is
put under train for the audit tools.
"""
import csv
import json
import os
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import cv2
import numpy as np

from prepare_v3 import POOL, iou, square

HERE = Path(__file__).resolve().parent
V2 = HERE / "synthetic_data" / "v2_2026-12-02_shared_fabric" / "scenes"


def covered(box, others):
    """Share of box covered by the union of the other boxes (rasterised at 2 px)."""
    x0, y0, x1, y1 = [int(v // 2) for v in box]
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    m = np.zeros((h, w), bool)
    for o in others:
        a0, b0, a1, b1 = [int(v // 2) for v in o]
        m[max(0, b0 - y0):max(0, min(h, b1 - y0)), max(0, a0 - x0):max(0, min(w, a1 - x0))] = True
    return float(m.mean())


def main():
    out, detector_path = Path(sys.argv[1]).resolve(), sys.argv[2]
    from ultralytics import YOLO
    det = YOLO(detector_path)
    rows, frames = [], []
    scenes = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else V2
    pattern = sys.argv[4] if len(sys.argv) > 4 else "*"
    for meta_file in sorted(scenes.glob(f"{pattern}/meta.json")):
        folder = meta_file.parent / "raw"
        images = json.loads(meta_file.read_text())["images"]
        for start in range(0, len(images), 16):
            chunk = images[start:start + 16]
            def load(m):
                f = folder / f"{m['file']}.png"
                return cv2.imread(str(f if f.exists() else meta_file.parent / "images" / f"{m['file']}.jpg"))
            pics = list(POOL.map(load, chunk))
            ok = [(m, p) for m, p in zip(chunk, pics) if p is not None]
            results = det.predict([p for _, p in ok], imgsz=1280, conf=0.25, classes=[0], verbose=False)
            for (m, pic), r in zip(ok, results):
                part = meta_file.parent.name
                people = m["people"]
                frames.append({"part": part, "file": m["file"], "people": len(people),
                               "has_target": any(p["target"] for p in people),
                               "visible": [p.get("visible", 1.0) for p in people]})
                boxes = r.boxes.xyxy.cpu().numpy() if len(r.boxes) else np.zeros((0, 4))
                pairs = sorted(((iou(boxes[d], p["box"]), d, j) for d in range(len(boxes)) for j, p in enumerate(people)), reverse=True)
                used, match = set(), {}
                for v, d, j in pairs:
                    if v >= 0.5 and d not in used and j not in match:
                        used.add(d)
                        match[j] = d
                for j, p in enumerate(people):
                    base = {"part": part, "still": m["file"], "role": p["person"], "body": p.get("body", ""), "target": p["target"],
                            "distance_m": p["distance_m"], "visible": p.get("visible"), "light": m["light"], "ground": m["ground"]}
                    if j not in match:
                        rows.append({**base, "file": "", "label": "", "reason": "missed by the detector"})
                        continue
                    box = boxes[match[j]]
                    share = covered(box, [q["box"] for k, q in enumerate(people) if k != j])
                    label = "target" if p["target"] else "other"
                    name = f"{part}__{m['file']}__{j}.jpg"
                    x0, y0, x1, y1 = box.astype(int)
                    crop = square(pic[max(0, y0):y1, max(0, x0):x1])
                    reason = "two people in the crop" if share > 0.20 else ""
                    if not reason:
                        dst = out / "crops" / "train" / label / name
                        dst.parent.mkdir(parents=True, exist_ok=True)
                        cv2.imwrite(str(dst), crop, [cv2.IMWRITE_JPEG_QUALITY, 95])
                    rows.append({**base, "file": name if not reason else "", "label": label if not reason else "",
                                 "reason": reason, "overlap": round(share, 3), "side_px": int(max(x1 - x0, y1 - y0))})
        print("DONE", meta_file.parent.name, len(images), flush=True)
    out.mkdir(parents=True, exist_ok=True)
    keys = sorted({k for r in rows for k in r})
    with open(out / "crops" / "index.csv", "w", newline="") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        w.writerows(rows)
    vis = [v for fr in frames for v in fr["visible"]]
    summary = {"frames": len(frames), "people": len(rows),
               "frames without the target": sum(not fr["has_target"] for fr in frames),
               "frames with the target alone": sum(fr["has_target"] and fr["people"] == 1 for fr in frames),
               "people per frame": round(len(rows) / len(frames), 2),
               "people under 90% visible": round(sum(v < 0.9 for v in vis) / len(vis), 3),
               "outcome": dict(Counter(r["label"] or r["reason"] for r in rows)),
               "kept crops by role": dict(Counter(r["role"] for r in rows if r["file"]))}
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
