"""Where should a model's cut-off come from? (version 3.7 row A3; problems C3, D2, D3)

    python -I tools/audit/cutoff_source.py NAME [NAME ...]        scoreboard names, e.g. cls_p_all_192 cls_p_all_soup4_192

For every training run the cut-off is picked so that 2% of other people's crops pass, on each of these rendered sources:
  own       the recipe's validation crops, as today (the first pool of its "val": version 3.6's val1 for the cls_p_* recipes)
  v3.2 val  version 3.2's validation crops only
  v3.6 val  version 3.6's val1 only
  others    crops of generators the cls_p_* recipes never train on: version 3.5's val1 and version 3.3's pilot validation
Then, at each cut-off: its spread over the runs (D2's mark: under 0.05), and on the real photos of 2026-12-12 the wearer's crops
found and the other people's crops let through (A3's mark: within 1 point of the 2% asked for). The real photos are only read
here; nothing is picked on them. Answers of the new sources are kept in runs/audit/scoreboard/NAME/cutoff_seedN.npz.
"""
import csv
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
SD = REPO / "sim/shirt_render/synthetic_data"
SOURCES = {
    "v3.2 val": [SD / "v3.2_2026-12-08_camera_grid/batches/a/crops"],
    "v3.6 val": [SD / "v3.6_2026-12-15_real_look_and_cover/batches/val1/crops"],
    "others": [SD / "v3.5_2026-12-09_near_follow_bundle/batches/val1/crops", SD / "v3.3_2026-12-09_people_states/batches/pilot1/crops"],
}
RATE = 0.02


def val_crops(folder):
    """(wearer's target crops, other people's crops) of a batch's validation split; "can't tell" of other people counts as other."""
    t = sorted((folder / "val" / "target").glob("*.jpg"))
    o = sorted((folder / "val" / "not_target").glob("*.jpg"))
    rows = csv.DictReader(open(folder / "index.csv", encoding="utf-8"))
    o += [folder / "val" / "cant_tell" / r["file"] for r in rows if r["split"] == "val" and r["file"] and r["label"] == "cant_tell" and r.get("target") != "True"]
    return t, o


def source_answers(name, seed, weights, imgsz):
    cache = REPO / "sim/shirt_render/runs/audit/scoreboard" / name / f"cutoff_seed{seed}.npz"
    want = {}
    for src, folders in SOURCES.items():
        t, o = [], []
        for f in folders:
            a, b = val_crops(f)
            t += a; o += b
        want[f"{src} target"], want[f"{src} other"] = t, o
    stamp = str(weights.stat().st_mtime_ns) + str(sum(len(v) for v in want.values()))
    if cache.exists():
        z = np.load(cache)
        if str(z["stamp"]) == stamp:
            return {k: z[k] for k in want}
    from ultralytics import YOLO
    import torch
    torch.set_num_threads(4)
    m = YOLO(str(weights)); ti = next(i for i, n in m.names.items() if n == "target")
    out = {}
    for k, ps in want.items():
        p = []
        for i in range(0, len(ps), 64):
            p += [float(r.probs.data[ti]) for r in m.predict([str(x) for x in ps[i:i + 64]], imgsz=imgsz, device="cpu", verbose=False)]
        out[k] = np.array(p)
    np.savez(cache, stamp=stamp, **out)
    return out


def cut_of(other):
    return float(np.sort(other)[::-1][int(RATE * len(other))])


def main(names):
    from compare_versions import answers, crops, RULES
    from scoreboard import models
    _, kind, _ = crops(RULES["real_tests"]["real 12-12"])
    wearer, other = kind == 1, kind == 0
    print(f"cut-off at {100 * RATE:g}% of other people's crops, picked on each source; real photos 2026-12-12: {wearer.sum()} wearer, {other.sum()} other")
    print(f"{'model':30} {'source':9} {'targets':>7} {'cut-off (runs)':>20} {'spread':>6} {'real found':>10} {'real others':>11}")
    for name in names:
        runs = models(name)
        real = answers(name)
        rows = {}
        for (seed, weights, imgsz, _val), a in zip(runs, real):
            src = source_answers(name, seed, weights, imgsz)
            cuts = {"own": (len(a["val target"]), cut_of(a["val other"]))}
            for s in SOURCES:
                cuts[s] = (len(src[f"{s} target"]), cut_of(src[f"{s} other"]))
            p = a["real 12-12"]
            for s, (n, c) in cuts.items():
                rows.setdefault(s, []).append((n, c, float((p[wearer] > c).mean()), float((p[other] > c).mean())))
        for s, v in rows.items():
            v = np.array(v)
            print(f"{name:30} {s:9} {int(v[0, 0]):7d} {np.mean(v[:, 1]):8.2f} ({np.min(v[:, 1]):.2f}-{np.max(v[:, 1]):.2f}) {np.ptp(v[:, 1]):6.2f}"
                  f" {100 * np.mean(v[:, 2]):9.1f}% {100 * np.mean(v[:, 3]):10.1f}%")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
