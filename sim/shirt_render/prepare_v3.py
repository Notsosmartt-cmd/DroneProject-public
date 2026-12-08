"""Make crops and three-way labels (and detector labels) for one batch of a version 3 pool.

    python prepare_v3.py BATCH_DIR DETECTOR [--calibrate]

Reads BATCH_DIR/frames/<scene>/meta.json, still_*.png and id_*.png (env_render.py) and the label rule in the pool's
pool.json. For every frame the stock person detector (1280 input, batches of 16) finds people, as in flight; each
detection is matched to a rendered person by overlap with that person's visible box (IoU >= 0.5, best first). Inside the
detection box, the identification pass gives that person's visible print-bearing area and visible print, and the share of
the box filled by other people. Counts are scaled to the classifier's input (the padded square crop resized to 128 px).

Label rule (pool.json "label_rule"): other people fill more than max_overlap of the box -> dropped (two people in one crop);
print-bearing area under min_area_128 -> cant_tell; the target with print at least min_print_128 -> target; the target
otherwise -> cant_tell; anyone else -> not_target. Optional "min_transmittance" (weather, from version 4): a person whose fog
transmittance at their distance (env_render.py --weather) is below it -> cant_tell. Optional "effective_print" (3.1 on): the
target's print counts as print_128 x transmittance / (1 + blur_px / blur_scale_px) before the min_print_128 test. Version 3 sets
neither, so nothing changes there.

Writes BATCH_DIR/crops/<split>/<label>/<scene>__<still>__<body>.jpg and crops/index.csv (every person, matched or not, with
all measures and the reason when dropped), BATCH_DIR/det/<split>/images (hard links to the frames) and det/<split>/labels
(YOLO, classes in the evidence3 order cant_tell, not_target, target, boxes over the visible extent), and
BATCH_DIR/prepare_summary.json. Stills listed in BATCH_DIR/excluded_stills.json ({"reason": ..., "stills": {scene: [still_NNNN,
...]}}, a rendering fault found after the batch was made) are left out of crops, detector labels and the index, and counted in
the summary. --calibrate writes only calibration.json (the measures for every matched person) for
setting the rule.
"""
import csv
import json
import os
import shutil
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import cv2
import numpy as np

from effects import square

ID_STEP = 20
CLASSES = ["cant_tell", "not_target", "target"]
POOL = ThreadPoolExecutor(os.cpu_count() or 4)


def decode(path):
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)              # B = print, G = area, R = person code, A = alpha
    k = np.rint(im[..., 2] / ID_STEP).astype(np.int32) - 1
    ids = np.where((im[..., 3] > 127) & (np.abs(im[..., 2].astype(np.int32) - (k + 1) * ID_STEP) <= 4) & (k >= 0), k, -1)
    return ids, (im[..., 1] > 127) & (ids >= 0), (im[..., 0] > 127) & (ids >= 0)


def iou(a, b):
    x0, y0, x1, y1 = max(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), min(a[3], b[3])
    inter = max(0, x1 - x0) * max(0, y1 - y0)
    return inter / max(1e-6, (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter)


def measures(box, code, ids, area, printed):
    x0, y0, x1, y1 = (int(round(v)) for v in box)
    x0, y0 = max(0, x0), max(0, y0)
    sub = ids[y0:y1, x0:x1]
    mine = sub == code
    side = max(x1 - x0, y1 - y0, 1)
    s = (128 / side) ** 2
    return {"side_px": side, "area_128": round(float((area[y0:y1, x0:x1] & mine).sum() * s), 1),
            "print_128": round(float((printed[y0:y1, x0:x1] & mine).sum() * s), 1),
            "overlap": round(float(((sub >= 0) & ~mine).sum() / max(1, sub.size)), 3), "own_share": round(float(mine.mean()), 3)}


def label_of(m, is_target, rule):
    if m["area_128"] < rule["min_area_128"]:
        return "cant_tell"
    if m.get("transmittance", 1.0) < rule.get("min_transmittance", 0.0):   # weather (version 4 on): print washed out by fog
        return "cant_tell"
    if is_target:
        printed = m["print_128"]
        if rule.get("effective_print"):              # 3.1 on: what survives fog and motion blur (calibrated by eye)
            printed = printed * m.get("transmittance", 1.0) / (1 + m.get("blur_px", 0) / rule.get("blur_scale_px", 8))
        return "target" if printed >= rule["min_print_128"] else "cant_tell"
    return "not_target"


def main():
    argv = sys.argv[1:]
    calibrate = "--calibrate" in argv
    argv = [a for a in argv if a != "--calibrate"]
    batch, detector_path = Path(argv[0]).resolve(), argv[1]
    pool_json = batch.parent.parent / "pool.json"
    rule = json.loads(pool_json.read_text())["label_rule"] if pool_json.exists() and not calibrate else None
    from ultralytics import YOLO
    det = YOLO(detector_path)
    rows, calib = [], []
    ex_file = batch / "excluded_stills.json"
    excluded = json.loads(ex_file.read_text()) if ex_file.exists() else {"stills": {}}
    if not calibrate:
        for d in ("crops", "det"):
            if (batch / d).exists():
                shutil.rmtree(batch / d)
    for meta_file in sorted((batch / "frames").glob("*/meta.json")):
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
                confs = r.boxes.conf.cpu().numpy() if len(r.boxes) else np.zeros(0)
                people = [p for p in m["people"] if p.get("pixels", 0) > 0]
                pairs = sorted(((iou(boxes[d], p["box_visible"]), d, j) for d in range(len(boxes)) for j, p in enumerate(people)), reverse=True)
                used_d, match = set(), {}
                for v, d, j in pairs:
                    if v >= 0.5 and d not in used_d and j not in match:
                        used_d.add(d)
                        match[j] = d
                split = m["split"]
                det_lines = []
                w = m.get("weather") or {}
                cam = w.get("camera_effects") or {}
                for j, p in enumerate(people):
                    vis = measures(p["box_visible"], p["code"], ids, area, printed)
                    if rule:
                        x0, y0, x1, y1 = p["box_visible"]
                        cls = label_of({**vis, "transmittance": p.get("transmittance", 1.0), "blur_px": cam.get("motion_blur_px", 0)},
                                       p["target"], rule)
                        det_lines.append(f"{CLASSES.index(cls)} {(x0 + x1) / 2 / frame.shape[1]:.6f} {(y0 + y1) / 2 / frame.shape[0]:.6f} "
                                         f"{(x1 - x0) / frame.shape[1]:.6f} {(y1 - y0) / frame.shape[0]:.6f}")
                    base = {"scene": meta["scene"], "still": m["file"], "split": split, "sky": w.get("sky") or m["sky"], "light": m["light"],
                            "weather": w.get("kind", "clear"), "transmittance": p.get("transmittance", 1.0),
                            "blur_px": cam.get("motion_blur_px", 0), "noise_255": cam.get("noise_sigma_255", 0), "jpeg_q": cam.get("jpeg_quality", 0),
                            "body": p["body"], "role": p["role"], "target": p["target"], "heading_to_camera_deg": p["heading_to_camera_deg"],
                            "distance_m": p["distance_m"], "camera_height_m": m["camera_height_m"], "visible_raycast": p["visible_raycast"],
                            "pixels": p["pixels"]}
                    if j not in match:
                        rows.append({**base, "file": "", "label": "", "reason": "missed by the detector"})
                        continue
                    d = match[j]
                    box = boxes[d]
                    mm = measures(box, p["code"], ids, area, printed)
                    if calibrate:
                        calib.append({**base, **mm})
                        continue
                    if mm["overlap"] > rule["max_overlap"]:
                        rows.append({**base, **mm, "file": "", "label": "", "reason": "two people in the crop"})
                        continue
                    cls = label_of({**mm, "transmittance": p.get("transmittance", 1.0), "blur_px": base["blur_px"]}, p["target"], rule)
                    name = f"{meta['scene']}__{m['file']}__{p['body']}.jpg"
                    out = batch / "crops" / split / cls / name
                    out.parent.mkdir(parents=True, exist_ok=True)
                    x0, y0, x1, y1 = box.astype(int)
                    cv2.imwrite(str(out), square(frame[max(0, y0):y1, max(0, x0):x1]), [cv2.IMWRITE_JPEG_QUALITY, 95])
                    rows.append({**base, **mm, "file": name, "label": cls, "det_conf": round(float(confs[d]), 3), "reason": ""})
                if rule:
                    img_dir, lab_dir = batch / "det" / split / "images", batch / "det" / split / "labels"
                    img_dir.mkdir(parents=True, exist_ok=True)
                    lab_dir.mkdir(parents=True, exist_ok=True)
                    stem = f"{meta['scene']}__{m['file']}"
                    if not (img_dir / f"{stem}.png").exists():
                        os.link(folder / f"{m['file']}.png", img_dir / f"{stem}.png")
                    (lab_dir / f"{stem}.txt").write_text("\n".join(det_lines) + ("\n" if det_lines else ""))
            print("PREPARED", meta["scene"], min(start + 16, len(images)), "of", len(images), flush=True)
    if calibrate:
        (batch / "calibration.json").write_text(json.dumps(calib, indent=1))
        print("CALIBRATION", len(calib), "matched people")
        return
    keys = sorted({k for r in rows for k in r})
    with open(batch / "crops" / "index.csv", "w", newline="") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        w.writerows(rows)
    summary = {"rule": rule, "people": len(rows),
               "excluded stills": {"reason": excluded.get("reason"), "count": sum(len(v) for v in excluded["stills"].values())},
               "by split and label": {s: dict(Counter(r["label"] or r["reason"] for r in rows if r["split"] == s)) for s in ("train", "val", "test")},
               "labels by role": {role: dict(Counter(r["label"] or r["reason"] for r in rows if r["role"] == role)) for role in sorted({r["role"] for r in rows})}}
    (batch / "prepare_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
