"""Learning curve: train the shirt classifier on 25%, 50% and 100% of a crop set's training scenes, same settings each
time, and score every model on the rendered test crops, the print-removed check and the real crops.

    python learning_curve.py VERSION_DIR REAL_DATA_DIR BASE_WEIGHTS OUT_DIR [--fractions 0.25,0.5,1.0] [--seeds 0]

VERSION_DIR: a synthetic_data version folder with crops/{train,val,test}/{target,other} and crops/index.csv, and
scenes_7400/_ablation/crops/test/target (the same test scenes with the print removed). Subsets are drawn by whole
scene (crops from one scene are near-copies), with the validation and test crops kept whole; each subset is built
from hard links, so no image is copied. Training settings are train_classifier.py's. The threshold of each model is
set on its own validation crops (eval_classifier.best_threshold), as for the first model. Writes OUT_DIR/curve.json.
"""
import csv
import json
import os
import random
import shutil
import sys
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import numpy as np
from ultralytics import YOLO

from eval_classifier import best_threshold, classifier_scores


def link_tree(files, dst):
    dst.mkdir(parents=True, exist_ok=True)
    for f in files:
        target = dst / f.name
        if not target.exists():
            os.link(f, target)


def scores_of(model, paths):
    return classifier_scores(model, [str(p) for p in paths]) if paths else np.array([])


def main():
    argv = sys.argv[1:]
    opts = {"--fractions": "0.25,0.5,1.0", "--seeds": "0"}
    for k in list(opts):
        if k in argv:
            i = argv.index(k)
            opts[k] = argv[i + 1]
            del argv[i:i + 2]
    version, real, base, out = Path(argv[0]), Path(argv[1]), Path(argv[2]).resolve(), Path(argv[3]).resolve()
    fractions = [float(x) for x in opts["--fractions"].split(",")]
    seeds = [int(x) for x in opts["--seeds"].split(",")]
    crops = version / "crops"
    rows = list(csv.DictReader(open(crops / "index.csv")))
    by_scene = defaultdict(list)
    for r in rows:
        if r["split"] == "train":
            by_scene[r["file"].rsplit("_", 1)[0]].append(r)
    scenes = sorted(by_scene)
    views = {r["crop"]: r["view"] for r in csv.DictReader(open(real / "views.csv"))}
    real_paths = sorted(real / "labels" / "crops" / "target" / r["crop"] for r in csv.DictReader(open(real / "labels" / "index.csv"))
                        if r["status"] == "target" and r["shirt_in_box"] == "1")             # as real_score.py: 253 crops
    test_target = sorted((crops / "test" / "target").glob("*.jpg"))
    test_other = sorted((crops / "test" / "other").glob("*.jpg"))
    blank = sorted((version / "scenes_7400" / "_ablation" / "crops" / "test" / "target").glob("*.jpg"))
    val_target = sorted((crops / "val" / "target").glob("*.jpg"))
    val_other = sorted((crops / "val" / "other").glob("*.jpg"))
    result = {"version": version.name, "train scenes": len(scenes), "runs": []}
    for seed in seeds:
        for frac in fractions:
            pick = random.Random(seed).sample(scenes, max(1, round(len(scenes) * frac)))
            name = f"frac{int(frac * 100):03d}_seed{seed}"
            data = out / name / "data"
            if data.exists():
                shutil.rmtree(data)
            for kind in ("target", "other"):
                files = [crops / "train" / kind / r["file"] for s in pick for r in by_scene[s] if r["kind"] == kind]
                link_tree(files, data / "train" / kind)
                link_tree(sorted((crops / "val" / kind).glob("*.jpg")), data / "val" / kind)
            n_target, n_other = (len(list((data / "train" / k).glob("*.jpg"))) for k in ("target", "other"))
            print("TRAIN", name, len(pick), "scenes", n_target, "target", n_other, "other", flush=True)
            model = YOLO(str(base))
            model.train(data=str(data), imgsz=128, epochs=25, patience=8, batch=256, device=0, workers=8,
                        project=str(out / name), name="cls", exist_ok=True, pretrained=True, amp=False, plots=False,
                        hsv_h=0.008, hsv_s=0.35, hsv_v=0.45, auto_augment=None, erasing=0.2, scale=0.25, fliplr=0.5,
                        degrees=5.0, seed=seed, verbose=False)
            best = YOLO(str(out / name / "cls" / "weights" / "best.pt"))
            vs_t, vs_o = scores_of(best, val_target), scores_of(best, val_other)
            thr = best_threshold(np.r_[vs_t, vs_o], np.r_[np.ones(len(vs_t), bool), np.zeros(len(vs_o), bool)])
            st, so, sb, sr = (scores_of(best, p) for p in (test_target, test_other, blank, real_paths))
            real_view = defaultdict(list)
            for p, s in zip(real_paths, sr):
                real_view[views.get(p.name, "unknown")].append(s >= thr)
            run = {"name": name, "fraction": frac, "seed": seed, "scenes": len(pick), "train target crops": n_target,
                   "train other crops": n_other, "threshold": round(float(thr), 2),
                   "rendered test: targets found": round(float((st >= thr).mean()), 3),
                   "rendered test: others wrongly accepted": round(float((so >= thr).mean()), 3),
                   "print removed: accepted": round(float((sb >= thr).mean()), 3),
                   "real: targets found": round(float((sr >= thr).mean()), 3),
                   "real by view": {v: [len(x), round(float(np.mean(x)), 3)] for v, x in sorted(real_view.items())},
                   "real at 0.87": round(float((sr >= 0.87).mean()), 3)}
            result["runs"].append(run)
            print("RESULT", json.dumps(run), flush=True)
            shutil.rmtree(data)                       # the hard links only; the crops stay where they are
            (out / "curve.json").write_text(json.dumps(result, indent=1))


if __name__ == "__main__":
    main()
