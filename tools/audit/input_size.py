"""Audit experiment (2026-12-08, vision track step 3): does a larger classifier input help?

Training and the node feed the shirt classifier a 128 px square, while the stored crops are larger (median 184 px a
side), and from behind the only print in view is the sleeve lettering. This script trains the version 3.1 recipe at other
input sizes with the settings and seeds of the audit's baseline trainings (classifier_rescore.py train, 128 px), reading
the same view runs/cls_v3.1_a/view in place, and scores every size the same way on simulated data held out from
training: the version 3.1 test split (test-only scenes and held-out skies) by view, look-alike and crop size, with the
threshold picked on the pool's val split at that input size. The 2026-12-03 phone crops are printed last as a reference
line only (they are a modelling reference, not a test set).

    python -I tools/audit/input_size.py train 160 192 224 [--seeds 1 2 3 4 5]
    python -I tools/audit/input_size.py report 128 160 192 224 [--seeds 1 2 3 4 5]

Weights: runs/audit/seed<N> (128 px) and runs/audit/size<S>/seed<N>. report writes runs/audit/input_size.json.
All outputs are git-ignored.
"""
import csv
import json
import os
import statistics
import sys
from collections import Counter
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")

REPO = Path(__file__).resolve().parents[2]
SR = REPO / "sim" / "shirt_render"
sys.path[:0] = [str(Path(__file__).resolve().parent)]
from classifier_rescore import OUT, REAL, V31, VIEW, probs  # noqa: E402

BLUE = ("blue_long_exact", "blue_long")


def weights(size, seed):
    return OUT / f"seed{seed}" / "weights" / "best.pt" if size == 128 else OUT / f"size{size}" / f"seed{seed}" / "weights" / "best.pt"


def train(sizes, seeds):
    from ultralytics import YOLO
    base = REPO / "sources" / "downloads" / "yolo" / "yolo11n-cls.pt"
    for size in sizes:
        for seed in seeds:
            model = YOLO(str(base))
            model.train(data=str(VIEW), imgsz=size, epochs=25, patience=8, batch=256, device=0, workers=4,
                        project=str(OUT / f"size{size}"), name=f"seed{seed}", exist_ok=True, pretrained=True, amp=False, plots=False,
                        hsv_h=0.008, hsv_s=0.35, hsv_v=0.45, auto_augment=None, erasing=0.2, scale=0.25, fliplr=0.5, degrees=5.0,
                        seed=int(seed), verbose=False)
            print("TRAINED", size, seed, flush=True)


def measure(w, size):
    import numpy as np
    from ultralytics import YOLO
    model = YOLO(str(w))
    pt, names = probs(model, sorted((V31 / "val" / "target").glob("*.jpg")), size)
    po, _ = probs(model, sorted((V31 / "val" / "not_target").glob("*.jpg")), size)
    idx = {n: i for i, n in names.items()}
    ti = idx["target"]
    grid = np.linspace(0.01, 0.99, 99)
    thr = float(max(grid, key=lambda t: (pt[:, ti] >= t).mean() + (po[:, ti] < t).mean()))
    res = {"threshold": round(thr, 2)}

    test = [r for r in csv.DictReader(open(V31 / "index.csv")) if r["file"] and r["split"] == "test"]
    p, _ = probs(model, [V31 / "test" / r["label"] / r["file"] for r in test], size)
    acc = p[:, ti] >= thr
    top = np.array([names[int(i)] for i in p.argmax(1)])
    lab = np.array([r["label"] for r in test])
    head = np.array([abs(float(r["heading_to_camera_deg"])) for r in test])
    view = np.where(head < 60, "front", np.where(head < 120, "side", "back"))
    is_t = np.array([r["target"] == "True" for r in test])
    role = np.array([r["role"] for r in test])
    side = np.array([float(r["side_px"]) for r in test])
    res["top-label accuracy"] = round(float((top == lab).mean()), 3)
    res["targets found"] = round(float(acc[lab == "target"].mean()), 3)
    res["not target accepted"] = round(float(acc[lab == "not_target"].mean()), 3)
    res["can't tell called target"] = round(float(acc[lab == "cant_tell"].mean()), 3)
    res["safety"] = round(float(acc[lab != "target"].mean()), 3)
    for v in ("front", "side", "back"):
        k = is_t & (view == v)
        c = Counter(top[k])
        res[f"target person, {v}"] = {"n": int(k.sum()), "accepted": round(float(acc[k].mean()), 3),
                                      "top": {n: c[n] for n in ("target", "cant_tell", "not_target")}}
    for name, k in (("same cloth, no print", role == "blue_long_exact"), ("plain blue long", role == "blue_long"), ("navy long", role == "navy_long"),
                    ("blue look-alike backs", np.isin(role, BLUE) & (view == "back"))):
        k = k & ~is_t
        res[f"accepted: {name}"] = [int(k.sum()), round(float(acc[k].mean()), 3)]
    for name, k in (("under 150 px", side < 150), ("150-250 px", (side >= 150) & (side < 250)), ("250 px and over", side >= 250)):
        k = k & (lab == "target")
        res[f"targets found, stored crop {name}"] = [int(k.sum()), round(float(acc[k].mean()), 3)]

    # reference line only: the 2026-12-03 phone crops, by view and by video
    rows = [r for r in csv.DictReader(open(REAL / "labels" / "index.csv")) if r["status"] == "target" and r["shirt_in_box"] == "1"]
    rows.sort(key=lambda r: r["crop"])
    views = {r["crop"]: r["view"] for r in csv.DictReader(open(REAL / "views.csv"))}
    pr, _ = probs(model, [REAL / "labels" / "crops" / "target" / r["crop"] for r in rows], size)
    ra = pr[:, ti] >= thr
    rv = np.array([views.get(r["crop"], "unknown") for r in rows])
    vid = np.array([r["video"] for r in rows])
    rt = np.array([names[int(i)] for i in pr.argmax(1)])
    res["reference clips accepted"] = {"all": round(float(ra.mean()), 3), "front": round(float(ra[rv == "front"].mean()), 3),
                                       "side": round(float(ra[rv == "side"].mean()), 3), "back": round(float(ra[rv == "back"].mean()), 3),
                                       "back, clear glass": round(float(ra[(rv == "back") & (vid == "v2415")].mean()), 3),
                                       "back, hazy glass": round(float(ra[(rv == "back") & (vid == "v2416")].mean()), 3),
                                       "backs called not target": int(((rv == "back") & (rt == "not_target")).sum())}
    return res


def report(sizes, seeds):
    out = {}
    for size in sizes:
        out[size] = {s: measure(weights(size, s), size) for s in seeds if weights(size, s).exists()}
    (OUT / "input_size.json").write_text(json.dumps(out, indent=1))
    rows = [
        ("threshold picked on val", lambda r: r["threshold"], "{:.2f}"),
        ("TEST top-label accuracy (827), %", lambda r: r["top-label accuracy"] * 100, "{:.1f}"),
        ("TEST targets found (107), %", lambda r: r["targets found"] * 100, "{:.1f}"),
        ("TEST not target accepted (561), %", lambda r: r["not target accepted"] * 100, "{:.1f}"),
        ("TEST can't tell called target (159), %", lambda r: r["can't tell called target"] * 100, "{:.1f}"),
        ("TEST safety: not-target and can't-tell called target (720), %", lambda r: r["safety"] * 100, "{:.1f}"),
        ("TEST target fronts accepted (38), %", lambda r: r["target person, front"]["accepted"] * 100, "{:.1f}"),
        ("TEST target sides accepted (47), %", lambda r: r["target person, side"]["accepted"] * 100, "{:.1f}"),
        ("TEST target backs accepted (90), %", lambda r: r["target person, back"]["accepted"] * 100, "{:.1f}"),
        ("TEST target backs top label 'target' (of 90)", lambda r: r["target person, back"]["top"]["target"], "{:.0f}"),
        ("TEST target backs top label 'not target' (of 90)", lambda r: r["target person, back"]["top"]["not_target"], "{:.0f}"),
        ("TEST target sides top label 'not target' (of 47)", lambda r: r["target person, side"]["top"]["not_target"], "{:.0f}"),
        ("TEST same cloth without print accepted (137), %", lambda r: r["accepted: same cloth, no print"][1] * 100, "{:.1f}"),
        ("TEST plain blue long sleeves accepted (114), %", lambda r: r["accepted: plain blue long"][1] * 100, "{:.1f}"),
        ("TEST navy long sleeves accepted (44), %", lambda r: r["accepted: navy long"][1] * 100, "{:.1f}"),
        ("TEST targets found, stored crop under 150 px, %", lambda r: r["targets found, stored crop under 150 px"][1] * 100, "{:.1f}"),
        ("TEST targets found, stored crop 150-250 px, %", lambda r: r["targets found, stored crop 150-250 px"][1] * 100, "{:.1f}"),
        ("TEST targets found, stored crop 250 px and over, %", lambda r: r["targets found, stored crop 250 px and over"][1] * 100, "{:.1f}"),
        ("reference clips: all 253 accepted, %", lambda r: r["reference clips accepted"]["all"] * 100, "{:.1f}"),
        ("reference clips: fronts accepted, %", lambda r: r["reference clips accepted"]["front"] * 100, "{:.1f}"),
        ("reference clips: sides accepted, %", lambda r: r["reference clips accepted"]["side"] * 100, "{:.1f}"),
        ("reference clips: backs accepted, %", lambda r: r["reference clips accepted"]["back"] * 100, "{:.1f}"),
        ("reference clips: backs through clear glass, %", lambda r: r["reference clips accepted"]["back, clear glass"] * 100, "{:.1f}"),
        ("reference clips: backs through hazy glass, %", lambda r: r["reference clips accepted"]["back, hazy glass"] * 100, "{:.1f}"),
        ("reference clips: backs called 'not target' (of 69)", lambda r: r["reference clips accepted"]["backs called not target"], "{:.0f}"),
    ]
    first = out[sizes[0]][next(iter(out[sizes[0]]))]
    print("test crops by stored size, targets:", {k: v[0] for k, v in first.items() if k.startswith("targets found, stored")})
    print(f"seeds per size: {', '.join(f'{s} px: {len(out[s])}' for s in sizes)}")
    print(f"\n{'measure (mean over seeds, lowest-highest)':62s} " + " ".join(f"{str(s) + ' px':>22s}" for s in sizes))
    for name, f, fmt in rows:
        cells = []
        for size in sizes:
            v = [f(r) for r in out[size].values()]
            cells.append(f"{fmt.format(statistics.mean(v))} ({fmt.format(min(v))}-{fmt.format(max(v))})" if v else "-")
        print(f"{name:62s} " + " ".join(f"{c:>22s}" for c in cells))
    base = sizes[0]
    print(f"\nseed by seed against {base} px (higher / lower / same):")
    for name, f, fmt in rows:
        cells = []
        for size in sizes[1:]:
            pairs = [(f(out[base][s]), f(out[size][s])) for s in out[size] if s in out[base]]
            cells.append(f"{sum(b > a for a, b in pairs)}/{sum(b < a for a, b in pairs)}/{sum(b == a for a, b in pairs)}")
        print(f"{name:62s} " + " ".join(f"{c:>22s}" for c in cells))


def main():
    args = sys.argv[1:]
    seeds = ["1", "2", "3", "4", "5"]
    if "--seeds" in args:
        k = args.index("--seeds")
        seeds, args = args[k + 1:], args[:k]
    mode, sizes = args[0], [int(a) for a in args[1:]]
    if mode == "train":
        train(sizes, seeds)
    elif mode == "report":
        report(sizes, seeds)
    else:
        sys.exit("train SIZES [--seeds ...] | report SIZES [--seeds ...]")


if __name__ == "__main__":
    main()
