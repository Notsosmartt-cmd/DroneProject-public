"""Data-quality audit for the shirt classifier (step 1, person crops) and the two-class detector (step 2, frames + YOLO labels).

    python data_audit.py crops  CROPS_DIR REAL_DATA_DIR OUT.json [--embed BASE_CLS_WEIGHTS]
    python data_audit.py frames SCENES_DIR OUT.json [--sizes 320,640]
    python data_audit.py gap RENDERED_CROPS_DIR REAL_DATA_DIR OUT.json --embed BASE_CLS_WEIGHTS
    python data_audit.py kid RENDERED_CROPS_DIR REAL_DATA_DIR OUT.json WEIGHTS_DIR

crops (CROPS_DIR has {train,val,test}/{target,other} and index.csv, as prepare_classifier.py writes):
  balance       crops per split and class, and the share of "other" crops that are hard look-alikes (blue or navy
                long sleeves, the same cloth without print) by split
  coverage      target crops by distance band, height band, visibility band and light, per split; cells under 30 flagged
  duplicates    near-identical crops (256-bit difference hash, <= 10 bits apart) within the training split and
                across train/test; leakage shows as test crops having training twins clearly more often than training
                crops have twins among themselves
  shortcut      can a trivial look (centre-region colour statistics and fine-texture energy, no print shape) tell the
                target from its hardest look-alike? 5-fold logistic regression accuracy; well above 0.5 means a cheap
                cue exists that the classifier may learn instead of the print
  real gap      with --embed: embeddings of the pretrained classifier (before fine-tuning, so no bias toward either set)
                for rendered target crops and the real target crops: how well a linear "rendered or real?" classifier
                separates them (0.5 = indistinguishable, 1.0 = fully separable), and the share of real crops whose
                nearest rendered crop is as close as rendered crops are to each other (coverage of the real crops)
frames (SCENES_DIR has part*/labels/*.txt and part*/meta.json, YOLO format class 0 person, 1 target):
  instances per class, boxes per image, images with no person (background-only share), boxes cut by the frame edge,
  box heights after scaling the frame to each detector input size (tiny = under 8 px), and visibility where meta.json has it.
Writes OUT.json and prints a short summary. Thresholds are rules of thumb noted in the wiki, not proven limits.
"""
import csv
import json
import os
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import cv2
import numpy as np

POOL = ThreadPoolExecutor(os.cpu_count() or 4)
HARD = ("blue_long", "blue_short", "navy_long", "blue_long_exact")


def dhash(path, n=16):
    """256-bit difference hash. Calibrated 2026-12-04 on version 1: at <= 10 bits apart, 1.2% of training crops have a
    twin in training and 0.8% of test crops (rendered from other seeds) have one in training; the 64-bit hash flagged
    over 60% of both, so it was too coarse for small crops of a person on grass."""
    g = cv2.resize(cv2.imread(str(path), cv2.IMREAD_GRAYSCALE), (n + 1, n), interpolation=cv2.INTER_AREA)
    return np.packbits((g[:, 1:] > g[:, :-1]).flatten())


def near_pairs(hashes_a, hashes_b=None, limit=10):
    """Count items in a with a near-identical item in b (or elsewhere in a): Hamming distance <= limit of 256 bits."""
    a = np.array(hashes_a)
    b = a if hashes_b is None else np.array(hashes_b)
    hits = 0
    for start in range(0, len(a), 256):
        bits = np.unpackbits(a[start:start + 256, None, :] ^ b[None, :, :], axis=2).sum(2)
        if hashes_b is None:
            bits[np.arange(len(bits)), np.arange(start, start + len(bits))] = 999
        hits += int((bits.min(1) <= limit).sum())
    return hits


def look_features(path):
    """Colour and texture of the centre of the crop (the chest), with no shape information."""
    im = cv2.imread(str(path))
    h, w = im.shape[:2]
    c = im[int(h * 0.2):int(h * 0.55), int(w * 0.3):int(w * 0.7)]
    hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(np.float32)
    g = cv2.cvtColor(c, cv2.COLOR_BGR2GRAY).astype(np.float32)
    lap = np.abs(cv2.Laplacian(g, cv2.CV_32F))
    return np.r_[hsv.mean(0), hsv.std(0), np.percentile(hsv[:, 2], [10, 50, 90]), lap.mean() / (g.std() + 1), lap.std() / (g.std() + 1)]


def band(value, edges):
    for lo, hi in zip(edges[:-1], edges[1:]):
        if lo <= value < hi:
            return f"{lo}-{hi}"
    return f">={edges[-1]}" if value >= edges[-1] else f"<{edges[0]}"


def audit_crops(crops, real, out, embed_weights=None):
    rows = list(csv.DictReader(open(crops / "index.csv")))
    path = lambda r: crops / r["split"] / r["kind"] / r["file"]
    rows = [r for r in rows if path(r).exists()]
    res = {"crops": str(crops)}
    res["balance"] = {s: {"target": sum(r["split"] == s and r["kind"] == "target" for r in rows),
                          "other": sum(r["split"] == s and r["kind"] == "other" for r in rows),
                          "hard look-alike share of other": round(np.mean([r["person"].startswith(HARD) for r in rows
                                                                          if r["split"] == s and r["kind"] == "other"] or [0]), 3)}
                      for s in ("train", "val", "test")}
    res["other kinds by split"] = {s: dict(Counter(r["person"] for r in rows if r["split"] == s and r["kind"] == "other").most_common())
                                   for s in ("train", "val", "test")}
    cov = {}
    for factor, key, edges in (("distance m", "distance_m", [0, 6, 10, 14, 18, 25]), ("height px", "height_px", [0, 60, 100, 160, 250, 400]),
                               ("visible", "visible", [0, 0.6, 0.8, 0.95, 1.01])):
        for s in ("train", "test"):
            c = Counter(band(float(r[key]), edges) for r in rows if r["split"] == s and r["kind"] == "target")
            cov[f"{factor} ({s})"] = dict(sorted(c.items()))
    for s in ("train", "test"):
        cov[f"light ({s})"] = dict(Counter(r["light"] for r in rows if r["split"] == s and r["kind"] == "target"))
    res["coverage of target crops"] = cov
    res["thin cells (under 30 target crops, train)"] = [f"{k}: {b}" for k, v in cov.items() if "(train)" in k for b, n in v.items() if n < 30]
    # duplicates and leakage
    train = [path(r) for r in rows if r["split"] == "train"]
    test = [path(r) for r in rows if r["split"] == "test"]
    ht, hs = list(POOL.map(dhash, train)), list(POOL.map(dhash, test))
    res["near duplicates"] = {"train crops with a near twin in train": near_pairs(ht), "train crops": len(ht),
                              "test crops with a near twin in train (leakage)": near_pairs(hs, ht), "test crops": len(hs)}
    # shortcut probe: target vs the same cloth without print (or the closest look-alikes there are)
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import cross_val_score
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    rng = np.random.default_rng(0)
    for split in ("train", "test"):
        tgt = [path(r) for r in rows if r["split"] == split and r["kind"] == "target"]
        for kinds in (("blue_long_exact",), ("blue_long", "navy_long", "blue_short")):
            neg = [path(r) for r in rows if r["split"] == split and r["kind"] == "other" and r["person"].startswith(kinds)]
            if len(neg) < 50:
                continue
            n = min(len(tgt), len(neg), 1500)
            a, b = rng.choice(tgt, n, replace=False), rng.choice(neg, n, replace=False)
            X = np.array(list(POOL.map(look_features, list(a) + list(b))))
            y = np.r_[np.ones(n), np.zeros(n)]
            acc = cross_val_score(make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)), X, y, cv=5).mean()
            res.setdefault("shortcut probe (colour and texture only)", {})[f"{split}: target vs {'/'.join(kinds)}"] = round(float(acc), 3)
    if embed_weights and real:
        rend = list(rng.choice([path(r) for r in rows if r["split"] == "train" and r["kind"] == "target"], 1000, replace=False))
        res["real gap (pretrained features)"] = real_gap(rend, real, embed_weights)
    out.write_text(json.dumps(res, indent=1))
    return res


def real_crop_paths(real):
    return [real / "labels" / "crops" / "target" / r["crop"] for r in csv.DictReader(open(real / "labels" / "index.csv"))
            if r["status"] == "target" and r["shirt_in_box"] == "1"]


def real_gap(rendered_paths, real, embed_weights):
    """How far rendered target crops are from the real ones in the pretrained classifier's feature space."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.metrics import pairwise_distances
    from sklearn.model_selection import cross_val_score
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from ultralytics import YOLO
    model = YOLO(str(embed_weights))

    def embed(paths):
        vecs = []
        for start in range(0, len(paths), 128):
            vecs.extend(v.cpu().numpy() for v in model.embed([str(p) for p in paths[start:start + 128]], imgsz=128, verbose=False))
        return np.array(vecs)

    er, ex = embed(real_crop_paths(real)), embed(list(rendered_paths))
    X, y = np.r_[ex, er], np.r_[np.zeros(len(ex)), np.ones(len(er))]
    acc = cross_val_score(make_pipeline(StandardScaler(), LogisticRegression(max_iter=3000, class_weight="balanced")), X, y,
                          cv=5, scoring="balanced_accuracy").mean()
    dxx = pairwise_distances(ex, ex)
    np.fill_diagonal(dxx, np.inf)
    typical = np.percentile(dxx.min(1), 95)
    dre = pairwise_distances(er, ex).min(1)
    return {"rendered vs real separable (balanced accuracy)": round(float(acc), 3),
            "real crops within the rendered set's typical neighbour distance": round(float((dre <= typical).mean()), 3),
            "median real-to-nearest-rendered distance over the rendered set's own": round(float(np.median(dre) / np.median(dxx.min(1))), 2),
            "real crops": len(er), "rendered crops": len(ex)}


def kid(rendered_dir, real, weights_dir, sample=1000):
    """Kernel Inception Distance (clean-fid, 'clean' resizing) between rendered crops and the real target crops; lower
    is closer. KID is unbiased at small sample sizes (253 real crops), unlike FID. clean-fid looks for its Inception
    weights in the current folder on Windows, so this runs from weights_dir (sources/downloads/models/cleanfid)."""
    import tempfile
    from cleanfid import fid
    rendered = sorted(Path(rendered_dir).glob("*.jpg"))
    if len(rendered) > sample:
        rendered = list(np.random.default_rng(0).choice(rendered, sample, replace=False))
    with tempfile.TemporaryDirectory(dir=weights_dir) as tmp:          # same drive as the crops, so hard links work
        a, b = Path(tmp) / "rendered", Path(tmp) / "real"
        a.mkdir(), b.mkdir()
        for p in rendered:
            os.link(p, a / Path(p).name)
        for p in real_crop_paths(real):
            os.link(p, b / p.name)
        here = os.getcwd()
        os.chdir(weights_dir)
        try:
            value = fid.compute_kid(str(a), str(b), mode="clean", num_workers=0, verbose=False)
        finally:
            os.chdir(here)
    return {"KID (clean-fid)": round(float(value), 4), "rendered crops": len(rendered), "real crops": len(real_crop_paths(real))}


def audit_frames(scenes, out, sizes=(320, 640)):
    stats = Counter()
    heights = {s: Counter() for s in sizes}
    boxes_per_image, vis = [], []
    for meta_file in sorted(scenes.glob("*/meta.json")):
        part = meta_file.parent
        meta = json.loads(meta_file.read_text())
        width, height = (meta["width"], meta["height"]) if isinstance(meta, dict) and "width" in meta else (1280, 720)
        images = meta["images"] if isinstance(meta, dict) else meta
        for m in images:
            for p in m.get("people", []):
                if "visible" in p:
                    vis.append(p["visible"])
        for lab in sorted((part / "labels").glob("*.txt")):
            lines = [l.split() for l in lab.read_text().split("\n") if l.strip()]
            stats["images"] += 1
            boxes_per_image.append(len(lines))
            if not lines:
                stats["background-only images"] += 1
            if not any(l[0] == "1" for l in lines):
                stats["images without the target"] += 1
            for c, cx, cy, w, h in ((l[0], *map(float, l[1:])) for l in lines):
                stats[f"class {c} boxes"] += 1
                if cx - w / 2 <= 0.002 or cx + w / 2 >= 0.998 or cy - h / 2 <= 0.002 or cy + h / 2 >= 0.998:
                    stats["boxes cut by the frame edge"] += 1
                for s in sizes:
                    px = h * height * s / max(width, height)          # letterboxed to s on the long side
                    heights[s][band(px, [0, 8, 16, 32, 64, 128])] += 1
    res = {"scenes": str(scenes), **dict(stats),
           "background-only share": round(stats["background-only images"] / max(1, stats["images"]), 3),
           "boxes per image": dict(sorted(Counter(boxes_per_image).items())),
           "box height in px at detector input": {str(s): dict(sorted(v.items())) for s, v in heights.items()},
           "visible share of people (where recorded)": {k: int(v) for k, v in zip(["<0.45", "0.45-0.9", ">=0.9"],
                                                       np.histogram(vis, [0, 0.45, 0.9, 1.01])[0])} if vis else None}
    out.write_text(json.dumps(res, indent=1))
    return res


def main():
    mode, argv = sys.argv[1], sys.argv[2:]
    if mode == "kid":                                   # kid RENDERED_CROPS_DIR REAL_DATA_DIR OUT.json WEIGHTS_DIR
        res = kid(argv[0], Path(argv[1]), Path(argv[3]).resolve())
        Path(argv[2]).write_text(json.dumps(res, indent=1))
    elif mode == "gap":                                   # gap RENDERED_CROPS_DIR REAL_DATA_DIR OUT.json --embed W
        k = argv.index("--embed")
        embed = Path(argv[k + 1])
        del argv[k:k + 2]
        res = real_gap(sorted(Path(argv[0]).glob("*.jpg")), Path(argv[1]), embed)
        Path(argv[2]).write_text(json.dumps(res, indent=1))
    elif mode == "crops":
        embed = None
        if "--embed" in argv:
            k = argv.index("--embed")
            embed = Path(argv[k + 1])
            del argv[k:k + 2]
        res = audit_crops(Path(argv[0]), Path(argv[1]), Path(argv[2]), embed)
    else:
        sizes = (320, 640)
        if "--sizes" in argv:
            k = argv.index("--sizes")
            sizes = tuple(int(x) for x in argv[k + 1].split(","))
            del argv[k:k + 2]
        res = audit_frames(Path(argv[0]), Path(argv[1]), sizes)
    print(json.dumps({k: v for k, v in res.items() if k != "other kinds by split"}, indent=1))


if __name__ == "__main__":
    main()
