"""Make crops and three-way labels (and detector labels) for one batch of a version 3 pool.

    python prepare_v3.py BATCH_DIR DETECTOR [--calibrate] [--rule RULE.json] [--out FOLDER]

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
setting the rule. --rule takes another label rule than the pool's and --out writes crops, det and the summary into another
folder (version 3.6, row 2: the same stills prepared two ways), so neither run deletes the other's.

shared_crop (version 3.6 on, row 8; wiki problem C10) replaces the max_overlap drop: see shared_crop().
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

# its neighbour effects.py is found also under `python -I`, which leaves the script's own folder off the path (problem P5,
# 2026-12-10: run that way the whole chain after it failed)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from effects import square  # noqa: E402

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


def others(box, code, ids, target_code):
    """Shares of the box filled by the one other person who fills most of it, and by the target (row 8)."""
    x0, y0, x1, y1 = (max(0, int(round(v))) for v in box)
    sub = ids[y0:y1, x0:x1]
    n = np.bincount(sub[sub >= 0].ravel(), minlength=16)
    rest = n.copy()
    rest[code] = 0
    size = max(1, sub.size)
    return {"top_other_share": round(float(rest.max() / size), 3),
            "target_share": round(float(n[target_code] / size), 3) if target_code is not None else 0.0}


def shared_crop(m, is_target, rule):
    """May this crop carry a label of its own? (label_rule "shared_crop": {"target_min": 1.0, "other_min": 2.0})
    The target's crop: while the target fills more than target_min times what any one other person fills. Somebody else's:
    while they fill at least other_min times what the target fills, and more than any one other person. Anything between is
    one box round two people: out of training and validation, kept from the test split in shared_crops/ with "shared_label" in the index, and scored apart."""
    r = rule["shared_crop"]
    if is_target:
        return m["own_share"] > r["target_min"] * m["top_other_share"]
    return m["own_share"] >= r["other_min"] * m["target_share"] and m["own_share"] > m["top_other_share"]

def native(m, rule):
    """With native_pixels in the rule (proposed 2026-12-09, audit finding 58): area_128 and print_128 count no more pixels than
    were rendered. A box smaller than 128 px a side is scaled up to the crop, which multiplied its pixel counts by
    (128 / side)^2 without adding any detail, so far, small look-alikes were labelled as showing a readable print."""
    if not rule.get("native_pixels") or not m.get("side_px"):
        return m
    f = min(1.0, (float(m["side_px"]) / 128) ** 2)
    return {**m, "area_128": m["area_128"] * f, "print_128": m["print_128"] * f}


def readable(m, rule):
    """Readable print at 128 px: the print (or, for a would-be role, where the print would be) scaled by what washes it
    out: fog transmittance and the lens's contrast loss multiply it, motion blur divides it (3.1 on: effective_print)."""
    m = native(m, rule)
    printed = m["print_128"]
    if rule.get("effective_print"):
        printed = printed * m.get("transmittance", 1.0) * (1 - m.get("contrast_loss", 0.0)) / (1 + m.get("blur_px", 0) / rule.get("blur_scale_px", 8))
    return printed


def label_of(m, is_target, rule, role=None):
    """target / not_target / cant_tell, or "band" for a readable print between the rule's margin_128 bounds (kept out of
    training; scored at min_print_128 in the test split). Without margin_128 and wouldbe_roles (versions 3 and 3.1) the
    rule is the earlier one: the target is target with at least min_print_128 of readable print, everyone else not target.
    wouldbe_roles (3.2 on): look-alikes whose identification pass draws where the shirt's print would be; they are not
    target only when that print would be readable, otherwise can't tell, as the target's plain back is."""
    wouldbe = is_target or role in rule.get("wouldbe_roles", ())
    # min_area_colour_128 (3.2 on): another colour shows at a smaller size than a print does, so people in other colours
    # are "not target" from a smaller visible area (the version 3.1 label audit flagged such crops labelled can't tell)
    min_area = rule["min_area_128"] if wouldbe else rule.get("min_area_colour_128", rule["min_area_128"])
    if native(m, rule)["area_128"] < min_area:
        return "cant_tell"
    if m.get("transmittance", 1.0) < rule.get("min_transmittance", 0.0):   # weather (version 4 on): print washed out by fog
        return "cant_tell"
    if wouldbe:
        lo, hi = rule.get("margin_128", (rule["min_print_128"], rule["min_print_128"]))
        p = readable(m, rule)
        # back_min_print_128 (version 3.4 on; audit finding 70): from behind (back_from_deg or more from facing the camera)
        # only the sleeve lettering shows, and out of fold the classifier sided with the target on half to two thirds of
        # target backs the single threshold called readable; a back view needs this much readable print to be target or
        # not target, and is can't tell below it (no band: the gap to the classifier's limit is the margin)
        if rule.get("back_min_print_128") and abs(m.get("heading_deg", 0.0)) >= rule.get("back_from_deg", 120):
            if p >= rule["back_min_print_128"]:
                return "target" if is_target else "not_target"
            return "cant_tell"
        if p >= hi:
            return "target" if is_target else "not_target"
        if p < lo:
            return "cant_tell"
        return "band"
    return "not_target"


def at_threshold(m, is_target, rule):
    """The single-threshold label of a band crop (the test split keeps band crops, labelled this way)."""
    if rule.get("back_min_print_128") and abs(m.get("heading_deg", 0.0)) >= rule.get("back_from_deg", 120):
        return ("target" if is_target else "not_target") if readable(m, rule) >= rule["back_min_print_128"] else "cant_tell"
    return ("target" if is_target else "not_target") if readable(m, rule) >= rule["min_print_128"] else "cant_tell"


def main():
    argv = sys.argv[1:]
    calibrate = "--calibrate" in argv
    argv = [a for a in argv if a != "--calibrate"]
    given = {}
    for k in ("--rule", "--out"):
        if k in argv:
            i = argv.index(k)
            given[k] = Path(argv[i + 1]).resolve()
            del argv[i:i + 2]
    batch, detector_path = Path(argv[0]).resolve(), argv[1]
    pool_json = batch.parent.parent / "pool.json"
    rule = json.loads(pool_json.read_text())["label_rule"] if pool_json.exists() and not calibrate else None
    if "--rule" in given:
        rule = json.loads(given["--rule"].read_text())
        rule = rule.get("label_rule", rule)
    dest = given.get("--out", batch)
    dest.mkdir(parents=True, exist_ok=True)
    from ultralytics import YOLO
    det = YOLO(detector_path)
    rows, calib = [], []
    ex_file = batch / "excluded_stills.json"
    excluded = json.loads(ex_file.read_text()) if ex_file.exists() else {"stills": {}}
    if not calibrate:
        for d in ("crops", "det", "shared_crops"):
            if (dest / d).exists():
                shutil.rmtree(dest / d)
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
                cam = m.get("camera_model") or w.get("camera_effects") or {}
                for j, p in enumerate(people):
                    vis = measures(p["box_visible"], p["code"], ids, area, printed)
                    if rule:
                        x0, y0, x1, y1 = p["box_visible"]
                        mv = {**vis, "transmittance": p.get("transmittance", 1.0), "blur_px": cam.get("motion_blur_px", 0),
                              "contrast_loss": cam.get("contrast_loss", 0.0), "heading_deg": p["heading_to_camera_deg"]}
                        cls = label_of(mv, p["target"], rule, p["role"])
                        if cls == "band":
                            cls = at_threshold(mv, p["target"], rule)
                        det_lines.append(f"{CLASSES.index(cls)} {(x0 + x1) / 2 / frame.shape[1]:.6f} {(y0 + y1) / 2 / frame.shape[0]:.6f} "
                                         f"{(x1 - x0) / frame.shape[1]:.6f} {(y1 - y0) / frame.shape[0]:.6f}")
                    base = {"scene": meta["scene"], "still": m["file"], "split": split, "sky": w.get("sky") or m["sky"], "light": m["light"],
                            "weather": w.get("kind", "clear"), "transmittance": p.get("transmittance", 1.0),
                            "blur_px": cam.get("motion_blur_px", 0), "noise_255": cam.get("noise_sigma_255", round(0.6 * cam.get("gain", 0), 2)),
                            "jpeg_q": cam.get("jpeg_quality", 0), "contrast_loss": cam.get("contrast_loss", 0.0),
                            "hfov_deg": cam.get("hfov_deg", meta.get("fov_deg", 66)), "cell": m.get("cell", {}).get("index", ""),
                            "body": p["body"], "role": p["role"], "target": p["target"], "heading_to_camera_deg": p["heading_to_camera_deg"],
                            "distance_m": p["distance_m"], "camera_height_m": m["camera_height_m"], "visible_raycast": p["visible_raycast"],
                            "pixels": p["pixels"], "state": p.get("kind", ""), "worn": "+".join(p.get("worn", []))}
                    if "job" in m:              # version 3.6.2: the one thing this still was dealt
                        base["job"] = m["job"]
                    if "shape" in m:            # version 3.6: what a recipe can take out again
                        near = m.get("beside") or {}
                        base |= {"shape": m["shape"], "cutoff": m.get("cutoff") or "", "look": m.get("look", ""), "lead_role": m.get("lead_role", ""),
                                 "beside": "yes" if near else "no", "beside_me": int(bool(near) and (p["target"] or near["body"] == p["body"])),
                                 "cover": p.get("cover", 0.0), "cover_prop": p.get("cover_prop", "none"),
                                 "covered": int(p.get("cover", 0.0) >= 0.05)}
                    if j not in match:
                        rows.append({**base, "file": "", "label": "", "reason": "missed by the detector"})
                        continue
                    d = match[j]
                    box = boxes[d]
                    mm = measures(box, p["code"], ids, area, printed)
                    if calibrate:
                        calib.append({**base, **mm, "box": [round(float(v), 1) for v in box]})
                        continue
                    shared = False
                    if rule.get("shared_crop"):
                        code = next((q["code"] for q in m["people"] if q["target"]), None)
                        mm |= others(box, p["code"], ids, code)
                        shared = not shared_crop(mm, p["target"], rule)
                        if shared and split != "test":
                            rows.append({**base, **mm, "file": "", "label": "", "reason": "shared crop"})
                            continue
                    elif mm["overlap"] > rule["max_overlap"]:
                        rows.append({**base, **mm, "file": "", "label": "", "reason": "two people in the crop"})
                        continue
                    mc = {**mm, "transmittance": p.get("transmittance", 1.0), "blur_px": base["blur_px"], "contrast_loss": base["contrast_loss"],
                          "heading_deg": p["heading_to_camera_deg"]}
                    cls = label_of(mc, p["target"], rule, p["role"])
                    in_band = cls == "band"
                    if in_band and split != "test":
                        rows.append({**base, **mm, "file": "", "label": "", "reason": "print band (kept out of training)"})
                        continue
                    if in_band:
                        cls = at_threshold(mc, p["target"], rule)
                    name = f"{meta['scene']}__{m['file']}__{p['body']}.jpg"
                    out = dest / "crops" / split / cls / name if not shared else dest / "shared_crops" / name     # outside crops/: no recipe reads it
                    out.parent.mkdir(parents=True, exist_ok=True)
                    x0, y0, x1, y1 = box.astype(int)
                    cv2.imwrite(str(out), square(frame[max(0, y0):y1, max(0, x0):x1]), [cv2.IMWRITE_JPEG_QUALITY, 95])
                    rows.append({**base, **mm, "file": "" if shared else name, "label": "" if shared else cls, **({"shared_label": cls} if rule.get("shared_crop") else {}), "det_conf": round(float(confs[d]), 3), "reason": "shared crop" if shared else "", "in_band": in_band,
                                 "readable_128": round(readable(mc, rule), 1)})
                if rule:
                    img_dir, lab_dir = dest / "det" / split / "images", dest / "det" / split / "labels"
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
    with open(dest / "crops" / "index.csv", "w", newline="") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        w.writerows(rows)
    summary = {"rule": rule, "people": len(rows),
               "excluded stills": {"reason": excluded.get("reason"), "count": sum(len(v) for v in excluded["stills"].values())},
               "by split and label": {s: dict(Counter(r["label"] or r["reason"] for r in rows if r["split"] == s)) for s in ("train", "val", "test")},
               "labels by role": {role: dict(Counter(r["label"] or r["reason"] for r in rows if r["role"] == role)) for role in sorted({r["role"] for r in rows})}}
    (dest / "prepare_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
