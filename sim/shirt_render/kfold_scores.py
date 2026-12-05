"""Out-of-fold classifier scores and feature vectors for a crop set, for cleanlab and FiftyOne.

    python kfold_scores.py VERSION_DIR BASE_WEIGHTS FULL_MODEL OUT_DIR [--folds 5]

Training crops: split into folds by whole scene; for each fold a classifier is trained on the other folds (same
settings as train_classifier.py) and scores the held-out fold, so every training crop gets a score from a model that
never saw it. Validation and test crops: scored by FULL_MODEL (trained on all training crops, never on them).
Feature vectors: the pretrained base classifier's embeddings (before any fine-tuning), for every crop.
Writes OUT_DIR/crops.csv (split, kind, file, path, scene, person, light, distance, visible, height, p_target, fold),
OUT_DIR/embeddings.npy (same row order). Fold models stay in OUT_DIR/fold*/.
"""
import csv
import os
import random
import shutil
import sys
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import numpy as np
from ultralytics import YOLO

from eval_classifier import classifier_scores
from learning_curve import link_tree


def main():
    argv = sys.argv[1:]
    folds = 5
    if "--folds" in argv:
        k = argv.index("--folds")
        folds = int(argv[k + 1])
        del argv[k:k + 2]
    version, base, full, out = Path(argv[0]), Path(argv[1]).resolve(), Path(argv[2]).resolve(), Path(argv[3]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    crops = version / "crops"
    rows = [r for r in csv.DictReader(open(crops / "index.csv")) if (crops / r["split"] / r["kind"] / r["file"]).exists()]
    for r in rows:
        r["path"] = str((crops / r["split"] / r["kind"] / r["file"]).resolve())
        r["scene"] = r["file"].rsplit("_", 1)[0]
    train = [r for r in rows if r["split"] == "train"]
    scenes = sorted({r["scene"] for r in train})
    random.Random(0).shuffle(scenes)
    fold_of = {s: i % folds for i, s in enumerate(scenes)}
    for k in range(folds):
        data = out / f"fold{k}" / "data"
        if data.exists():
            shutil.rmtree(data)
        for kind in ("target", "other"):
            link_tree([Path(r["path"]) for r in train if r["kind"] == kind and fold_of[r["scene"]] != k], data / "train" / kind)
            link_tree(sorted((crops / "val" / kind).glob("*.jpg")), data / "val" / kind)
        weights = out / f"fold{k}" / "cls" / "weights" / "best.pt"
        if not weights.exists():
            print("FOLD", k, "training", flush=True)
            YOLO(str(base)).train(data=str(data), imgsz=128, epochs=25, patience=8, batch=256, device=0, workers=8,
                                  project=str(out / f"fold{k}"), name="cls", exist_ok=True, pretrained=True, amp=False,
                                  plots=False, hsv_h=0.008, hsv_s=0.35, hsv_v=0.45, auto_augment=None, erasing=0.2,
                                  scale=0.25, fliplr=0.5, degrees=5.0, seed=0, verbose=False)
        shutil.rmtree(data)
        held = [r for r in train if fold_of[r["scene"]] == k]
        for r, p in zip(held, classifier_scores(YOLO(str(weights)), [r["path"] for r in held])):
            r["p_target"], r["fold"] = round(float(p), 4), k
        print("FOLD", k, "scored", len(held), flush=True)
    rest = [r for r in rows if r["split"] != "train"]
    for r, p in zip(rest, classifier_scores(YOLO(str(full)), [r["path"] for r in rest])):
        r["p_target"], r["fold"] = round(float(p), 4), "full"
    base_model = YOLO(str(base))
    vecs = []
    for start in range(0, len(rows), 256):
        vecs.extend(v.cpu().numpy() for v in base_model.embed([r["path"] for r in rows[start:start + 256]], imgsz=128, verbose=False))
    np.save(out / "embeddings.npy", np.array(vecs, dtype=np.float32))
    keys = ["split", "kind", "file", "path", "scene", "person", "light", "distance_m", "visible", "height_px", "p_target", "fold"]
    with open(out / "crops.csv", "w", newline="") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k) for k in keys})
    print("DONE", len(rows), "crops", flush=True)


if __name__ == "__main__":
    main()
