"""Score trained shirt classifiers on the same tests, side by side.

    python compare_models.py OUT_DIR NAME=WEIGHTS[@THRESHOLD] [NAME=WEIGHTS[@THRESHOLD] ...]

THRESHOLD: a number, or "v31val" to set it on version 3.1 batch a's validation crops (eval_classifier.best_threshold, as for
the first model), or "v1val" for version 1's validation crops. Each model is scored, with its threshold, on:
  real        the 253 real target crops of 2026-12-03, by view (views.csv)
  v1 test     version 1's rendered test crops (targets found; others wrongly accepted, by kind)
  v1 print removed   version 1's test targets rendered without the print (accepted)
  v3.1 test   version 3.1 batch a's test scenes and held-out skies (targets found; not-target crops wrongly accepted, by
              role; can't-tell crops called target; targets found and not-target accepted by weather). Version 3 batch a
              (deprecated, faulty identification pass) is no longer used.
The solo grid is scored separately with grid_score.py (this script writes OUT_DIR/<name>_thresholds.json for it).
Writes OUT_DIR/compare.json and prints a table.
"""
import csv
import json
import os
import sys
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

import numpy as np
from ultralytics import YOLO

from eval_classifier import best_threshold, classifier_scores

HERE = Path(__file__).resolve().parent
REAL = HERE.parent.parent / "sources" / "downloads" / "target_shirt_2026-12-03"
V1 = HERE / "synthetic_data" / "v1_2026-12-02_first_synthetic_set"
V3A = HERE / "synthetic_data" / "v3.1_2026-12-04_fixed_weather" / "batches" / "a" / "crops"


def scores(model, paths):
    return classifier_scores(model, [str(p) for p in paths]) if paths else np.array([])


def rate(s, thr):
    return round(float((s >= thr).mean()), 3) if len(s) else None


def main():
    out = Path(sys.argv[1]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    views = {r["crop"]: r["view"] for r in csv.DictReader(open(REAL / "views.csv"))}
    real = sorted(REAL / "labels" / "crops" / "target" / r["crop"] for r in csv.DictReader(open(REAL / "labels" / "index.csv"))
                  if r["status"] == "target" and r["shirt_in_box"] == "1")
    v1_rows = [r for r in csv.DictReader(open(V1 / "crops" / "index.csv")) if r["split"] == "test"]
    v1_blank = sorted((V1 / "scenes_7400" / "_ablation" / "crops" / "test" / "target").glob("*.jpg"))
    v3_rows = [r for r in csv.DictReader(open(V3A / "index.csv")) if r["file"] and r["split"] == "test"]
    results = {}
    for spec in sys.argv[2:]:
        name, rest = spec.split("=", 1)
        weights, _, thr_spec = rest.partition("@")
        model = YOLO(weights)
        if thr_spec in ("v31val", "v1val"):
            if thr_spec == "v31val":
                t = sorted((V3A / "val" / "target").glob("*.jpg"))
                o = sorted((V3A / "val" / "not_target").glob("*.jpg"))
            else:
                t = sorted((V1 / "crops" / "val" / "target").glob("*.jpg"))
                o = sorted((V1 / "crops" / "val" / "other").glob("*.jpg"))
            st, so = scores(model, t), scores(model, o)
            thr = best_threshold(np.r_[st, so], np.r_[np.ones(len(st), bool), np.zeros(len(so), bool)])
        else:
            thr = float(thr_spec or 0.5)
        res = {"weights": weights, "threshold": round(thr, 2), "threshold from": thr_spec or "0.5"}
        sr = scores(model, real)
        by_view = defaultdict(list)
        for p, s in zip(real, sr):
            by_view[views.get(p.name, "unknown")].append(s)
        res["real"] = {"all": [len(sr), rate(sr, thr)], **{v: [len(x), rate(np.array(x), thr)] for v, x in sorted(by_view.items())}}
        s1 = scores(model, [V1 / "crops" / "test" / r["kind"] / r["file"] for r in v1_rows])
        kinds = np.array([r["kind"] for r in v1_rows])
        person = [r["person"] for r in v1_rows]
        groups = defaultdict(list)
        for p, s, k in zip(person, s1, kinds):
            if k == "other":
                groups[p.rstrip("_mf") if p.startswith("blue_long") else p].append(s)
        res["v1 test"] = {"targets found": rate(s1[kinds == "target"], thr), "others wrongly accepted": rate(s1[kinds == "other"], thr),
                          "by kind": {g: [len(x), rate(np.array(x), thr)] for g, x in sorted(groups.items())}}
        res["v1 print removed: accepted"] = rate(scores(model, v1_blank), thr)
        s3 = scores(model, [V3A / "test" / r["label"] / r["file"] for r in v3_rows])
        labels = np.array([r["label"] for r in v3_rows])
        roles = defaultdict(list)
        for r, s in zip(v3_rows, s3):
            if r["label"] == "not_target":
                roles[r["role"]].append(s)
        weathers = np.array([r["weather"] for r in v3_rows])
        res["v3.1 test"] = {"targets found": rate(s3[labels == "target"], thr),
                          "not target wrongly accepted": rate(s3[labels == "not_target"], thr),
                          "by role": {g: [len(x), rate(np.array(x), thr)] for g, x in sorted(roles.items())},
                          "can't tell called target": [int((labels == "cant_tell").sum()), rate(s3[labels == "cant_tell"], thr)],
                          "by weather (targets found, not target accepted)": {
                              w: [rate(s3[(weathers == w) & (labels == "target")], thr), rate(s3[(weathers == w) & (labels == "not_target")], thr)]
                              for w in sorted(set(weathers))}}
        results[name] = res
        v1_eval = json.loads((V1 / "model" / "shirt_eval.json").read_text())
        (out / f"{name}_thresholds.json").write_text(json.dumps({"classifier": {"threshold": thr},
                                                                 "colour check": v1_eval["colour check"]}, indent=1))
        print(name, json.dumps(res), flush=True)
    (out / "compare.json").write_text(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
