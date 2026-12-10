"""Audit experiment (2026-12-08, finding 32): does the label rule cause the "not target" answers on real back views?

The pool rule labels the target's plain back "can't tell" and a look-alike's plain back "not target". The recipe
sim/shirt_render/recipes/cls_v3.1_a_backs_ct.json files the back views (heading 120 degrees or more) of the two blue
long-sleeve look-alikes under "can't tell" in its view; nothing in the pool changes. This script trains that recipe with
the same settings and seeds as the audit's baseline trainings (classifier_rescore.py train) and scores both sets of
models the same way: threshold picked on the pool's own val labels, the real target crops by view, the version 3.1 test
split by the pool's own labels, and the evidence each crop would add to the node's lock score
((1 - p_cant) x clip(ln(p_target / p_not), -3, 3) per frame).

    python -I tools/audit/relabel_backs.py build              pools.py builds runs/cls_v3.1_a_backs_ct/view, then balances it
    python -I tools/audit/relabel_backs.py train 1 2 3 4 5    one training per seed into runs/audit/relabel/seed<N>
    python -I tools/audit/relabel_backs.py report 1 2 3 4 5   both arms scored; writes runs/audit/relabel/report.json
    bash tools/audit/relabel_video.sh                         both arms on video test set 1 (about 3 minutes a run)
    python -I tools/audit/relabel_backs.py video 1 2 3 4 5    table of those runs under the three lock rules

Baseline weights are read from runs/audit/seed<N>/weights/best.pt. All outputs are git-ignored.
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
sys.path[:0] = [str(Path(__file__).resolve().parent), str(SR)]
from classifier_rescore import OUT, REAL, V31, probs, score  # noqa: E402

RECIPE = SR / "recipes" / "cls_v3.1_a_backs_ct.json"
RUN = OUT / "relabel"
ARMS = {"baseline": lambda s: OUT / f"seed{s}" / "weights" / "best.pt",
        "relabelled": lambda s: RUN / f"seed{s}" / "weights" / "best.pt"}
BLUE = ("blue_long_exact", "blue_long")


def build():
    from pools import build as build_view
    from train_classifier import balance
    view = build_view(RECIPE)
    counts = balance(view / "train")
    record = json.loads((view.parent / "view.json").read_text())
    print("relabelled rows:", json.dumps(record.get("relabelled")))
    print("training classes after balancing:", json.dumps(counts))
    (view.parent / "train_counts.json").write_text(json.dumps({"after balancing": counts}, indent=1))
    return view


def train(seeds):
    from ultralytics import YOLO
    view = SR / "runs" / "cls_v3.1_a_backs_ct" / "view"
    base = REPO / "sources" / "downloads" / "yolo" / "yolo11n-cls.pt"
    for seed in seeds:
        model = YOLO(str(base))
        model.train(data=str(view), imgsz=128, epochs=25, patience=8, batch=256, device=0, workers=4,
                    project=str(RUN), name=f"seed{seed}", exist_ok=True, pretrained=True, amp=False, plots=False,
                    hsv_h=0.008, hsv_s=0.35, hsv_v=0.45, auto_augment=None, erasing=0.2, scale=0.25, fliplr=0.5, degrees=5.0,
                    seed=int(seed), verbose=False)
        print("TRAINED", seed, flush=True)


def evidence(p, idx):
    import numpy as np
    eps = 1e-6
    llr = np.clip(np.log((p[:, idx["target"]] + eps) / (p[:, idx["not_target"]] + eps)), -3, 3)
    return (1 - p[:, idx["cant_tell"]]) * llr


def measure(weights):
    import numpy as np
    from ultralytics import YOLO
    res = score(weights)                      # threshold from the pool's own val labels, as for the baseline
    thr = res["threshold"]
    model = YOLO(str(weights))
    views = {r["crop"]: r["view"] for r in csv.DictReader(open(REAL / "views.csv"))}
    real = sorted(REAL / "labels" / "crops" / "target" / r["crop"] for r in csv.DictReader(open(REAL / "labels" / "index.csv"))
                  if r["status"] == "target" and r["shirt_in_box"] == "1")
    pr, names = probs(model, real)
    idx = {n: i for i, n in names.items()}
    ev = evidence(pr, idx)
    v = np.array([views.get(p.name, "unknown") for p in real])
    res["real evidence per crop"] = {k: {"mean": round(float(ev[v == k].mean()), 2), "share at or below -1": round(float((ev[v == k] <= -1).mean()), 3),
                                         "share at or above +1": round(float((ev[v == k] >= 1).mean()), 3)} for k in ("front", "side", "back", "bent")}
    test = [r for r in csv.DictReader(open(V31 / "index.csv")) if r["file"] and r["split"] == "test"]
    pt, _ = probs(model, [V31 / "test" / r["label"] / r["file"] for r in test])
    et = evidence(pt, idx)
    top = np.array([names[int(i)] for i in pt.argmax(1)])
    acc = pt[:, idx["target"]] >= thr
    lab = np.array([r["label"] for r in test])
    back = np.array([abs(float(r["heading_to_camera_deg"])) >= 120 for r in test])
    who = np.array(["target" if r["target"] == "True" else "blue look-alike" if r["role"] in BLUE else "navy" if r["role"] == "navy_long" else "other" for r in test])
    nt = lab != "target"
    res["test: not-target and can't-tell crops called target"] = [int(nt.sum()), round(float(acc[nt].mean()), 3)]
    groups = {}
    for g in ("target", "blue look-alike", "navy", "other"):
        for part, m in (("back", back), ("front or side", ~back)):
            k = (who == g) & m
            c = Counter(top[k])
            groups[f"{g}, {part}"] = {"n": int(k.sum()), "accepted": round(float(acc[k].mean()), 3), "evidence mean": round(float(et[k].mean()), 2),
                                      "top": {n: c[n] for n in ("target", "cant_tell", "not_target")}}
    res["test by person and view"] = groups
    return res


def report(seeds):
    out = {arm: {} for arm in ARMS}
    for arm, where in ARMS.items():
        for s in seeds:
            out[arm][s] = measure(where(s))
    RUN.mkdir(parents=True, exist_ok=True)
    (RUN / "report.json").write_text(json.dumps(out, indent=1))

    def col(arm, f):
        return [f(out[arm][s]) for s in seeds]

    rows = [
        ("threshold picked on val", lambda r: r["threshold"], "{:.2f}"),
        ("REAL crops accepted, all 253", lambda r: r["real all"][1] * 100, "{:.1f}"),
        ("REAL fronts accepted (94)", lambda r: r["real by view"]["front"][1] * 100, "{:.1f}"),
        ("REAL sides accepted (65)", lambda r: r["real by view"]["side"][1] * 100, "{:.1f}"),
        ("REAL backs accepted (69)", lambda r: r["real by view"]["back"][1] * 100, "{:.1f}"),
        ("REAL backs top label 'not target' (of 69)", lambda r: r["real top label by view"]["back"].get("not_target", 0), "{:.0f}"),
        ("REAL backs top label 'can't tell' (of 69)", lambda r: r["real top label by view"]["back"].get("cant_tell", 0), "{:.0f}"),
        ("REAL backs evidence per crop, mean", lambda r: r["real evidence per crop"]["back"]["mean"], "{:+.2f}"),
        ("REAL backs with evidence at or below -1, %", lambda r: r["real evidence per crop"]["back"]["share at or below -1"] * 100, "{:.1f}"),
        ("REAL fronts evidence per crop, mean", lambda r: r["real evidence per crop"]["front"]["mean"], "{:+.2f}"),
        ("TEST targets found (107), %", lambda r: r["v3.1 test: targets found"][1] * 100, "{:.1f}"),
        ("TEST not target accepted (561), %", lambda r: r["v3.1 test: not target accepted"][1] * 100, "{:.1f}"),
        ("TEST can't tell called target (159), %", lambda r: r["v3.1 test: can't tell called target"][1] * 100, "{:.1f}"),
        ("TEST not-target and can't-tell called target (720), %", lambda r: r["test: not-target and can't-tell crops called target"][1] * 100, "{:.1f}"),
        ("TEST blue look-alike backs accepted, %", lambda r: r["test by person and view"]["blue look-alike, back"]["accepted"] * 100, "{:.1f}"),
        ("TEST blue look-alike backs evidence, mean", lambda r: r["test by person and view"]["blue look-alike, back"]["evidence mean"], "{:+.2f}"),
        ("TEST blue look-alike fronts and sides accepted, %", lambda r: r["test by person and view"]["blue look-alike, front or side"]["accepted"] * 100, "{:.1f}"),
        ("TEST blue look-alike fronts and sides evidence, mean", lambda r: r["test by person and view"]["blue look-alike, front or side"]["evidence mean"], "{:+.2f}"),
        ("TEST navy backs accepted, %", lambda r: r["test by person and view"]["navy, back"]["accepted"] * 100, "{:.1f}"),
        ("TEST target backs evidence, mean", lambda r: r["test by person and view"]["target, back"]["evidence mean"], "{:+.2f}"),
        ("TEST target backs top label 'not target' (of 90)", lambda r: r["test by person and view"]["target, back"]["top"]["not_target"], "{:.0f}"),
    ]
    n0 = out["baseline"][seeds[0]]["test by person and view"]
    print("test back views: " + ", ".join(f"{k} n={v['n']}" for k, v in n0.items() if k.endswith("back")))
    print(f"\n{'measure':56s} {'baseline, seeds ' + ' '.join(seeds):34s} {'mean':>7s}   {'relabelled, seeds ' + ' '.join(seeds):34s} {'mean':>7s}   better in")
    for name, f, fmt in rows:
        a, b = col("baseline", f), col("relabelled", f)
        up = sum(y > x for x, y in zip(a, b))
        down = sum(y < x for x, y in zip(a, b))
        print(f"{name:56s} {' '.join(fmt.format(x) for x in a):34s} {fmt.format(statistics.mean(a)):>7s}   "
              f"{' '.join(fmt.format(x) for x in b):34s} {fmt.format(statistics.mean(b)):>7s}   higher in {up}, lower in {down} of {len(seeds)}")


def video(seeds):
    """Table from runs/audit/lock_replay_video_relabel.json (made by relabel_video.sh): video test set 1, detector at
    1280 px, each model's saved answers replayed with A the video test's own lock rule, B the node's evidence cap and
    frame weight, C B plus the node's takeover of a locked track that has no box."""
    table = {r["run"]: r for r in json.loads((OUT / "lock_replay_video_relabel.json").read_text())}
    for variant, what in (("A", "the video test's own rule"), ("B", "the node's cap and frame weight"), ("C", "B plus takeover of an empty track")):
        print(f"\n== lock rule {variant}: {what}")
        print(f"   {'':12s} {'pass marks':>10s} {'locked on target':>17s} {'worst back hold':>16s} {'wrong locks':>12s} {'wrong-lock s':>13s}")
        for arm in ARMS:
            got = [table[f"{arm}_seed{s}"][variant] for s in seeds if f"{arm}_seed{s}" in table]
            for s, g in zip(seeds, got):
                print(f"   {arm[:10]:10s} {s} {g['marks']:>10s} {g['locked_share'] * 100:16.1f}% {g['worst_back_hold'] * 100:15.1f}% {g['wrong_lock_events']:12d} {g['wrong_lock_s']:13.2f}")
            if got:
                print(f"   {arm[:10]:10s} mean {statistics.mean(int(g['marks'][0]) for g in got):8.1f}/5 {statistics.mean(g['locked_share'] for g in got) * 100:16.1f}% "
                      f"{statistics.mean(g['worst_back_hold'] for g in got) * 100:15.1f}% {statistics.mean(g['wrong_lock_events'] for g in got):12.1f} "
                      f"{statistics.mean(g['wrong_lock_s'] for g in got):13.2f}   failed marks: "
                      + "; ".join(f"{k} x{v}" for k, v in Counter(f for g in got for f in g["failed"]).most_common()))


def main():
    mode, seeds = sys.argv[1], sys.argv[2:] or ["1", "2", "3", "4", "5"]
    if mode == "build":
        build()
    elif mode == "train":
        train(seeds)
    elif mode == "report":
        report(seeds)
    elif mode == "video":
        video(seeds)
    else:
        sys.exit("build | train SEEDS | report SEEDS | video SEEDS")


if __name__ == "__main__":
    main()
