"""cleanlab Datalab audit of classifier crops (step 1 data), from kfold_scores.py's out-of-fold scores and features.

    python cleanlab_crops.py QUALITY_DIR

QUALITY_DIR holds crops.csv and embeddings.npy. Checks with cleanlab's core (its Datalab front-end needs extra
packages): label issues by confident learning on the out-of-fold scores; outliers by nearest-neighbour distance on the
pretrained classifier's embeddings (most unusual 1%); out-of-fold accuracy by person kind (underperforming groups).
Near duplicates come from fiftyone_crops.py. Writes QUALITY_DIR/cleanlab_crops.json and cleanlab_{label,outlier}_worst.jpg
(48 crops each, with label, out-of-fold score, person kind and visible share).
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import cv2
import numpy as np


def main():
    q = Path(sys.argv[1])
    from cleanlab.filter import find_label_issues
    from cleanlab.outlier import OutOfDistribution
    from cleanlab.rank import get_label_quality_scores
    rows = list(csv.DictReader(open(q / "crops.csv")))
    emb = np.load(q / "embeddings.npy")
    p = np.array([float(r["p_target"]) for r in rows])
    probs = np.c_[1 - p, p]
    labels = np.array([1 if r["kind"] == "target" else 0 for r in rows])
    quality = get_label_quality_scores(labels, probs)                       # self-confidence; low = suspicious
    label_flag = find_label_issues(labels, probs, n_jobs=1)                 # confident learning
    ood = OutOfDistribution()
    outlier_score = ood.fit_score(features=emb)                             # nearest-neighbour distance; low = unusual
    outlier_flag = outlier_score < np.percentile(outlier_score, 1)          # the most unusual 1%
    res = {"crops": len(rows), "method": "cleanlab core (confident learning, out-of-fold scores; kNN outliers on pretrained features)"}
    totals = Counter(r["person"] for r in rows)
    for issue, flag, score in (("label", label_flag, quality), ("outlier", outlier_flag, outlier_score)):
        res[f"{issue}: flagged"] = int(flag.sum())
        res[f"{issue}: flagged share by split"] = {s: round(float(flag[[r["split"] == s for r in rows]].mean()), 4) for s in ("train", "val", "test")}
        by_kind = Counter(rows[i]["person"] for i in np.nonzero(flag)[0])
        res[f"{issue}: flagged share by person kind"] = {k: round(by_kind[k] / totals[k], 4) for k in sorted(totals)}
        worst = np.argsort(score)[:48]
        res[f"{issue}: worst"] = [{"file": rows[i]["file"], "split": rows[i]["split"], "label": rows[i]["kind"], "person": rows[i]["person"],
                                   "p_target": rows[i]["p_target"], "visible": rows[i]["visible"], "height_px": rows[i]["height_px"],
                                   "score": round(float(score[i]), 4)} for i in worst[:30]]
        tiles = []
        for i in worst:
            im = cv2.resize(cv2.imread(rows[i]["path"]), (160, 160))
            cv2.rectangle(im, (0, 0), (160, 30), (0, 0, 0), -1)
            cv2.putText(im, f'{rows[i]["kind"][:6]} p={float(rows[i]["p_target"]):.2f}', (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1)
            cv2.putText(im, f'{rows[i]["person"][:14]} v={rows[i]["visible"]}', (3, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1)
            tiles.append(im)
        cv2.imwrite(str(q / f"cleanlab_{issue}_worst.jpg"), np.vstack([np.hstack(tiles[k:k + 12]) for k in range(0, 48, 12)]))
    # where the out-of-fold models fail, by group (an "underperforming group" check)
    thr = 0.5
    groups = defaultdict(list)
    for r, pi in zip(rows, p):
        groups[(r["kind"], r["person"])].append((pi >= thr) == (r["kind"] == "target"))
    res["out-of-fold accuracy by group (threshold 0.5)"] = {f"{k[0]} {k[1]}": [len(v), round(float(np.mean(v)), 3)] for k, v in sorted(groups.items())}
    (q / "cleanlab_crops.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps({k: v for k, v in res.items() if "worst" not in k}, indent=1, default=str))


if __name__ == "__main__":
    main()
