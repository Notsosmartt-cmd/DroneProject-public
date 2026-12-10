"""Audit check (2026-12-08): re-score the saved shirt classifiers, then train the version 3.1 recipe again with other
seeds to see how much the real-footage numbers move from run to run.

    python -I tools/audit/classifier_rescore.py score
    python -I tools/audit/classifier_rescore.py train 1 2 3 4 5

score: the saved version 3.1 model (threshold set on its val crops, and at 0.30) and the version 1 model (0.87) on the
real target crops by view and on version 3.1 batch a's test split.
train: one training per seed with train_classifier.py's settings, reading the recipe's view runs/cls_v3.1_a/view in
place (built by pools.py; nothing is copied or merged), then the same scores. The saved model in runs/cls_v3.1_a/cls
is not touched. Output: sim/shirt_render/runs/audit/ (rescore.json, seed<N>.json, seed<N>/ weights; git-ignored).
"""
import csv
import json
import os
import sys
from collections import Counter, defaultdict
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

REPO = Path(__file__).resolve().parents[2]
SR = REPO / "sim" / "shirt_render"
OUT = SR / "runs" / "audit"
REAL = REPO / "sources" / "downloads" / "target_shirt_2026-12-03"
V31 = SR / "synthetic_data" / "v3.1_2026-12-04_fixed_weather" / "batches" / "a" / "crops"
VIEW = SR / "runs" / "cls_v3.1_a" / "view"


def load_sets():
    views = {r["crop"]: r["view"] for r in csv.DictReader(open(REAL / "views.csv"))}
    real = sorted(REAL / "labels" / "crops" / "target" / r["crop"] for r in csv.DictReader(open(REAL / "labels" / "index.csv"))
                  if r["status"] == "target" and r["shirt_in_box"] == "1")
    test = [r for r in csv.DictReader(open(V31 / "index.csv")) if r["file"] and r["split"] == "test"]
    return views, real, test


def probs(model, paths, imgsz=128):
    import numpy as np
    out = []
    names = None
    for start in range(0, len(paths), 256):
        for r in model.predict([str(p) for p in paths[start:start + 256]], imgsz=imgsz, device=0, verbose=False):
            names = r.names
            out.append(r.probs.data.cpu().numpy())
    return np.array(out), names


def score(weights, thr=None):
    import numpy as np
    from ultralytics import YOLO
    model = YOLO(str(weights))
    views, real, test = load_sets()
    res = {"weights": str(weights)}
    vt = sorted((V31 / "val" / "target").glob("*.jpg"))
    vo = sorted((V31 / "val" / "not_target").glob("*.jpg"))
    pt, names = probs(model, vt)
    po, _ = probs(model, vo)
    ti = {n: i for i, n in names.items()}["target"]
    if thr is None:
        grid = np.linspace(0.01, 0.99, 99)
        thr = float(max(grid, key=lambda t: (pt[:, ti] >= t).mean() + (po[:, ti] < t).mean()))
    res["threshold"] = round(thr, 2)
    res["val: targets found / not target accepted"] = [round(float((pt[:, ti] >= thr).mean()), 3), round(float((po[:, ti] >= thr).mean()), 3)]
    pr, _ = probs(model, real)
    acc = pr[:, ti] >= thr
    by = defaultdict(list)
    top = defaultdict(Counter)
    for p, a, row in zip(real, acc, pr):
        v = views.get(p.name, "unknown")
        by[v].append(bool(a))
        top[v][names[int(row.argmax())]] += 1
    res["real all"] = [len(acc), round(float(acc.mean()), 3)]
    res["real by view"] = {v: [len(x), round(sum(x) / len(x), 3)] for v, x in sorted(by.items())}
    if len(names) == 3:
        res["real top label by view"] = {v: dict(c) for v, c in sorted(top.items())}
    p3, _ = probs(model, [V31 / "test" / r["label"] / r["file"] for r in test])
    lab = np.array([r["label"] for r in test])
    a3 = p3[:, ti] >= thr
    res["v3.1 test: targets found"] = [int((lab == "target").sum()), round(float(a3[lab == "target"].mean()), 3)]
    res["v3.1 test: not target accepted"] = [int((lab == "not_target").sum()), round(float(a3[lab == "not_target"].mean()), 3)]
    res["v3.1 test: can't tell called target"] = [int((lab == "cant_tell").sum()), round(float(a3[lab == "cant_tell"].mean()), 3)]
    return res


def main():
    mode = sys.argv[1]
    OUT.mkdir(parents=True, exist_ok=True)
    if mode == "score":
        out = {"v31a": score(SR / "runs" / "cls_v3.1_a" / "cls" / "weights" / "best.pt"),
               "v31a at 0.30": score(SR / "runs" / "cls_v3.1_a" / "cls" / "weights" / "best.pt", 0.30),
               "v1 at 0.87": score(SR / "synthetic_data" / "v1_2026-12-02_first_synthetic_set" / "model" / "shirt_cls" / "weights" / "best.pt", 0.87)}
        (OUT / "rescore.json").write_text(json.dumps(out, indent=1))
        print(json.dumps(out, indent=1))
        return
    from ultralytics import YOLO
    base = REPO / "sources" / "downloads" / "yolo" / "yolo11n-cls.pt"
    for seed in sys.argv[2:]:
        model = YOLO(str(base))
        model.train(data=str(VIEW), imgsz=128, epochs=25, patience=8, batch=256, device=0, workers=4,
                    project=str(OUT), name=f"seed{seed}", exist_ok=True, pretrained=True, amp=False, plots=False,
                    hsv_h=0.008, hsv_s=0.35, hsv_v=0.45, auto_augment=None, erasing=0.2, scale=0.25, fliplr=0.5, degrees=5.0,
                    seed=int(seed), verbose=False)
        res = score(OUT / f"seed{seed}" / "weights" / "best.pt")
        (OUT / f"seed{seed}.json").write_text(json.dumps(res, indent=1))
        print("SEED", seed, json.dumps(res), flush=True)


if __name__ == "__main__":
    main()
