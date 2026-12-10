"""Compare scoreboard entries without their thresholds: targets found at a fixed share of wrong accepts.

    python -I tools/audit/operating_point.py NAME [NAME ...] [--at 0.02,0.05]

A recipe's threshold is picked on its own validation split, which for a pilot holds a few dozen targets, so two recipes can
sit at very different thresholds (0.09 against 0.43 in the version 3.3 pilot) and their "targets found" and "wrong accepts"
then mostly show the threshold. Here every seed's scores on each test split are swept: the threshold is set where the
not-target and can't-tell crops called target reach the given share, and the targets found there are reported (mean over
seeds, lowest-highest), plus the area under the whole curve.
"""
import csv
import os
import sys

os.environ.setdefault("YOLO_OFFLINE", "True")
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scoreboard as sb


def main():
    args = sys.argv[1:]
    at = [0.02, 0.05]
    if "--at" in args:
        i = args.index("--at")
        at = [float(x) for x in args[i + 1].split(",")]
        del args[i:i + 2]
    from ultralytics import YOLO
    res = {}
    for name in args:
        for s, w, imgsz, _ in sb.models(name):
            if not w.exists():
                continue
            m = YOLO(str(w))
            for split, crops in sb.SPLITS.items():
                if not (crops / "index.csv").exists():
                    continue
                rows = [r for r in csv.DictReader(open(crops / "index.csv")) if r["file"] and r["split"] == "test"]
                if not rows:
                    continue
                pt, _, _ = sb.probs(m, [crops / "test" / r["label"] / r["file"] for r in rows], imgsz)
                lab = np.array([r["label"] for r in rows])
                t, o = np.sort(pt[lab == "target"]), np.sort(pt[lab != "target"])[::-1]
                out = []
                for a in at:
                    k = int(np.floor(a * len(o)))                  # this many wrong accepts allowed
                    thr = o[k] if k < len(o) else 0.0             # accept strictly above the (k+1)-th highest non-target score
                    out.append(float((t > thr).mean()))
                grid = np.linspace(0, 1, 201)
                fa = np.array([(o >= g).mean() for g in grid]); tp = np.array([(t >= g).mean() for g in grid])
                order = np.argsort(fa)
                out.append(float(np.trapz(tp[order], fa[order])))
                res.setdefault((split, name), []).append(out)
    cols = [f"found at {a:.0%} wrong" for a in at] + ["area under curve"]
    print(f"{'test split':18s} {'entry':26s} " + " ".join(f"{c:>26s}" for c in cols))
    for (split, name), v in sorted(res.items()):
        a = np.array(v)
        print(f"{split:18s} {name:26s} " + " ".join(f"{a[:, k].mean():10.3f} ({a[:, k].min():.3f}-{a[:, k].max():.3f})" for k in range(a.shape[1])))


if __name__ == "__main__":
    main()
