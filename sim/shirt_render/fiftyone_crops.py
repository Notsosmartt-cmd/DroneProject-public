"""FiftyOne Brain checks on classifier crops, from kfold_scores.py's out-of-fold scores and features.

    G:/DroneProject/.venv-fiftyone/Scripts/python.exe fiftyone_crops.py QUALITY_DIR DATASET_NAME

Runs in the separate FiftyOne environment (numpy and OpenCV there differ from the main one); reads crops.csv and
embeddings.npy written by the main environment. Builds a persistent FiftyOne dataset (DATASET_NAME, for browsing in the
FiftyOne App later) with split tags, ground truth, out-of-fold predictions and the embeddings, then computes:
uniqueness and representativeness (from the embeddings), hardness and mistakenness (from the predictions), near
duplicates, and leaky splits (training crops too close to validation or test crops). Writes QUALITY_DIR/fiftyone_crops.json.
"""
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np


def main():
    q, name = Path(sys.argv[1]), sys.argv[2]
    import fiftyone as fo
    import fiftyone.brain as fob
    rows = list(csv.DictReader(open(q / "crops.csv")))
    emb = np.load(q / "embeddings.npy")
    if fo.dataset_exists(name):
        fo.delete_dataset(name)
    ds = fo.Dataset(name, persistent=True)
    samples = []
    for r in rows:
        p = min(max(float(r["p_target"]), 1e-6), 1 - 1e-6)
        pred = "target" if p >= 0.5 else "other"
        samples.append(fo.Sample(filepath=r["path"], tags=[r["split"]], split=r["split"], person=r["person"], light=r["light"],
                                 visible=float(r["visible"]), height_px=float(r["height_px"]),
                                 ground_truth=fo.Classification(label=r["kind"]),
                                 predictions=fo.Classification(label=pred, confidence=max(p, 1 - p),
                                                               logits=[math.log(1 - p), math.log(p)])))
    ds.add_samples(samples)
    ds.default_classes = ["other", "target"]
    ds.save()
    ids = ds.values("id")
    fob.compute_uniqueness(ds, embeddings=emb)
    fob.compute_representativeness(ds, embeddings=emb)
    fob.compute_hardness(ds, "predictions")
    fob.compute_mistakenness(ds, "predictions", label_field="ground_truth")
    dup = fob.compute_near_duplicates(ds, embeddings=emb)
    leaks = fob.compute_leaky_splits(ds, splits=["train", "val", "test"], embeddings=emb)
    split_of = dict(zip(ids, ds.values("split")))
    res = {"dataset": name, "crops": len(ds)}
    for field in ("uniqueness", "representativeness", "hardness", "mistakenness"):
        vals = np.array(ds.values(field), dtype=float)
        groups = defaultdict(list)
        for v, s, k in zip(vals, ds.values("split"), ds.values("ground_truth.label")):
            groups[f"{s} {k}"].append(v)
        res[field] = {g: {"median": round(float(np.median(x)), 4), "p90": round(float(np.percentile(x, 90)), 4)} for g, x in sorted(groups.items())}
    view = ds.sort_by("mistakenness", reverse=True).limit(30)
    res["most mistaken"] = [{"file": Path(s.filepath).name, "split": s.split, "label": s.ground_truth.label, "person": s.person,
                             "p_target": round(math.exp(s.predictions.logits[1]), 3),
                             "mistakenness": round(s.mistakenness, 3)} for s in view]
    dups = dup.neighbors_map
    res["near duplicates"] = {"crops with a near duplicate": len(dups) + sum(len(v) for v in dups.values()),
                              "groups": len(dups), "threshold (embedding distance)": getattr(getattr(dup, "config", None), "threshold", None)}
    leak_view = leaks.leaks_view() if hasattr(leaks, "leaks_view") else leaks
    leak_ids = set(leak_view.values("id"))
    res["leaky splits"] = {"crops involved": len(leak_ids),
                           "by split": {s: sum(1 for i in leak_ids if split_of[i] == s) for s in ("train", "val", "test")},
                           "threshold (embedding distance)": getattr(getattr(leaks, "config", None), "threshold", None)}
    (q / "fiftyone_crops.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({k: v for k, v in res.items() if k != "most mistaken"}, indent=1, default=str))


if __name__ == "__main__":
    main()
