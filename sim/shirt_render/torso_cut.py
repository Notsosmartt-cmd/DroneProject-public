"""Cut upper-body crops for the shirt classifier from stills already rendered (candidate C21, agreed 2026-12-10).

    python -I torso_cut.py SOURCE_POOL SOURCE_BATCH [--min-height 200] [--pool FOLDER]

Reads the source batch's frames, meta.json and identification passes (env_render.py) and writes a batch of the torso
pool (data_pools.json "torso1"): synthetic_data/torso1_2026-12-10_upper_body/batches/<SOURCE_POOL>_<SOURCE_BATCH>/crops/
<split>/<label>/<scene>__<still>__<body>.jpg and crops/index.csv. The source pool is only read.

As in flight: the stock person detector (1280 input) finds people; each detection is matched to a rendered person
(IoU >= 0.5 with their visible box, best first). People whose detector box is under --min-height px tall are skipped:
the torso crop is for a person large in the picture (the close follow: about 570 px tall at 2.5 m), where the
whole-person crop throws pixels away. The torso box is the detector box's width and the rows from TOP to BOTTOM of its
height (shoulders to hips), padded with grey to a square (effects.square) as every classifier crop is; the node cuts
the same box (detector.cpp, classifier_torso).

Labels: the source pool's label rule (prepare_v3.label_of) with the measures taken inside the torso box and scaled to
the 128 px crop, plus the back-view rule of version 3.5 (row 3, C2): seen from behind (120 degrees or more from facing
the camera), the target needs 80 px of readable print for a firm label, else "can't tell". A source pool whose rule has
shared_crop (version 3.6 on) keeps its own back threshold and its shared-crop rule, and goes to a torso pool of its own
(--pool), since the batches of one pool share one label rule. Split = the source still's
split, so test-only scenes and held-out skies stay test.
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

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from effects import square  # noqa: E402
from prepare_v3 import POOL, decode, iou, label_of, at_threshold, others, readable, shared_crop  # noqa: E402

TOP, BOTTOM = 0.10, 0.58          # shares of the detector box's height: shoulders to hips
OUT_POOL = HERE / "synthetic_data" / "torso1_2026-12-10_upper_body"
DETECTOR = HERE.parents[1] / "sources" / "downloads" / "yolo" / "yolo11n.pt"


def torso_box(box):
    x0, y0, x1, y1 = (float(v) for v in box)
    h = y1 - y0
    return [x0, y0 + TOP * h, x1, y0 + BOTTOM * h]


def measures(box, code, ids, area, printed):
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    x0, y0 = max(0, x0), max(0, y0)
    sub = ids[y0:y1, x0:x1]
    mine = sub == code
    side = max(x1 - x0, y1 - y0, 1)
    s = (128 / side) ** 2
    return {"torso_side_px": side, "area_128": round(float((area[y0:y1, x0:x1] & mine).sum() * s), 1),
            "print_128": round(float((printed[y0:y1, x0:x1] & mine).sum() * s), 1),
            "overlap": round(float(((sub >= 0) & ~mine).sum() / max(1, sub.size)), 3), "own_share": round(float(mine.mean()), 3)}


def main():
    args = sys.argv[1:]
    min_h = 200
    if "--min-height" in args:
        i = args.index("--min-height")
        min_h = int(args[i + 1])
        del args[i:i + 2]
    out_pool = OUT_POOL
    if "--pool" in args:
        i = args.index("--pool")
        out_pool = HERE / "synthetic_data" / args[i + 1]
        del args[i:i + 2]
    pool_name, batch_name = args
    reg = json.loads((HERE / "data_pools.json").read_text())["pools"]
    src = HERE / reg[pool_name]["path"] / "batches" / batch_name
    rule = dict(json.loads((src.parent.parent / "pool.json").read_text())["label_rule"])
    own_rule = bool(rule.get("shared_crop"))
    if own_rule == (out_pool == OUT_POOL):
        raise SystemExit("a source with a shared_crop rule needs --pool with a torso pool of its own; the older ones go to torso1")
    if not own_rule:
        rule.update(back_min_print_128=80, back_from_deg=120)
    out = out_pool / "batches" / f"{pool_name}_{batch_name}"
    if (out / "crops").exists():
        raise SystemExit(f"{out}/crops exists: a batch is written once (docs/DATA_POOLS.md)")
    from ultralytics import YOLO
    det = YOLO(str(DETECTOR))
    ex_file = src / "excluded_stills.json"
    excluded = json.loads(ex_file.read_text()) if ex_file.exists() else {"stills": {}}
    rows = []
    for meta_file in sorted((src / "frames").glob("*/meta.json")):
        meta = json.loads(meta_file.read_text())
        folder = meta_file.parent
        skip = set(excluded["stills"].get(folder.name, []))
        images = [m for m in meta["images"] if m["file"] not in skip]
        for start in range(0, len(images), 16):
            chunk = images[start:start + 16]
            frames = list(POOL.map(lambda m: cv2.imread(str(folder / f"{m['file']}.png")), chunk))
            idmaps = list(POOL.map(lambda m: decode(folder / f"id_{m['file'][6:]}.png"), chunk))
            results = det.predict(frames, imgsz=1280, conf=0.25, classes=[0], verbose=False)
            for m, frame, (ids, area, printed), r in zip(chunk, frames, idmaps, results):
                boxes = r.boxes.xyxy.cpu().numpy() if len(r.boxes) else np.zeros((0, 4))
                people = [p for p in m["people"] if p.get("pixels", 0) > 0]
                pairs = sorted(((iou(boxes[d], p["box_visible"]), d, j) for d in range(len(boxes)) for j, p in enumerate(people)), reverse=True)
                used, match = set(), {}
                for v, d, j in pairs:
                    if v >= 0.5 and d not in used and j not in match:
                        used.add(d)
                        match[j] = d
                w = m.get("weather") or {}
                cam = m.get("camera_model") or w.get("camera_effects") or {}
                for j, p in match.items():
                    p = people[j]
                    box = boxes[match[j]]
                    if box[3] - box[1] < min_h:
                        continue
                    tb = torso_box(box)
                    mm = measures(tb, p["code"], ids, area, printed)
                    base = {"scene": meta["scene"], "still": m["file"], "split": m["split"], "light": m["light"],
                            "weather": w.get("kind", "clear"), "body": p["body"], "role": p["role"], "target": p["target"],
                            "heading_to_camera_deg": p["heading_to_camera_deg"], "distance_m": p["distance_m"],
                            "camera_height_m": m["camera_height_m"], "person_h_px": round(float(box[3] - box[1]), 1),
                            "state": p.get("kind", ""), "worn": "+".join(p.get("worn", [])), "source": f"{pool_name}/{batch_name}"}
                    if own_rule:
                        base |= {"shape": m.get("shape", ""), "beside": "yes" if m.get("beside") else "no", "covered": int(p.get("cover", 0.0) >= 0.05)}
                        mm |= others(tb, p["code"], ids, next((q["code"] for q in m["people"] if q["target"]), None))
                        if not shared_crop(mm, p["target"], rule):
                            rows.append({**base, **mm, "file": "", "label": "", "reason": "shared crop"})
                            continue
                    elif mm["overlap"] > rule["max_overlap"]:
                        rows.append({**base, **mm, "file": "", "label": "", "reason": "two people in the crop"})
                        continue
                    mc = {**mm, "transmittance": p.get("transmittance", 1.0), "blur_px": cam.get("motion_blur_px", 0),
                          "contrast_loss": cam.get("contrast_loss", 0.0), "heading_deg": p["heading_to_camera_deg"]}
                    cls = label_of(mc, p["target"], rule, p["role"])
                    if cls == "band":
                        if m["split"] != "test":
                            rows.append({**base, **mm, "file": "", "label": "", "reason": "print band (kept out of training)"})
                            continue
                        cls = at_threshold(mc, p["target"], rule)
                    name = f"{meta['scene']}__{m['file']}__{p['body']}.jpg"
                    path = out / "crops" / m["split"] / cls / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    x0, y0, x1, y1 = (int(round(v)) for v in tb)
                    cv2.imwrite(str(path), square(frame[max(0, y0):y1, max(0, x0):x1]), [cv2.IMWRITE_JPEG_QUALITY, 95])
                    rows.append({**base, **mm, "file": name, "label": cls, "reason": "", "readable_128": round(readable(mc, rule), 1)})
            print("CUT", meta["scene"], min(start + 16, len(images)), "of", len(images), flush=True)
    keys = sorted({k for r in rows for k in r})
    (out / "crops").mkdir(parents=True, exist_ok=True)
    with open(out / "crops" / "index.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, keys)
        wr.writeheader()
        wr.writerows(rows)
    summary = {"source": f"{pool_name}/{batch_name}", "min_height_px": min_h, "torso_rows": [TOP, BOTTOM], "rule": rule,
               "by split and label": {s: dict(Counter(r["label"] or r["reason"] for r in rows if r["split"] == s)) for s in ("train", "val", "test")}}
    (out / "batch.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary["by split and label"]))


if __name__ == "__main__":
    main()
