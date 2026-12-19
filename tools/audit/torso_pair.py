"""The main shirt classifier and the torso classifier as the node uses them together (problem D18): the torso's "target" counts where the main
one's top answer is "can't tell" (identity_rules.cpp, torso_when_unsure), for people 200 px and taller.
    python -I tools/audit/torso_pair.py pick TORSO OUT.txt        the torso run for the chain, by the rendered validation crops alone
    python -I tools/audit/torso_pair.py score OUT.txt [cpu] [--try] [--of OLD,NEW[,NEW]]   every pair, on rendered test people and on the real photos
        (--of: torso entries to compare with the first one named; without it, the new torso classifier with the old one and with its control)
Marks: sim/shirt_render/synthetic_data/torso2_2026-12-18_upper_body/MANIFEST.md. Ranges: 95%, people drawn by still (real: by ten
seconds of a clip) and runs drawn with them, widened for five runs as compare_versions.py does. The real photos pick nothing."""
import csv
import os
import sys
from collections import defaultdict
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")
import cv2
import numpy as np

REPO = Path(__file__).resolve().parents[2]
SR = REPO / "sim/shirt_render"
sys.path.insert(0, str(SR))
from effects import square  # noqa: E402

SYN, BOARD, REAL = SR / "synthetic_data", SR / "runs/audit/scoreboard", REPO / "sources/downloads/real_2026-12-12/crops"
T1, T2 = SYN / "torso1_2026-12-10_upper_body/batches", SYN / "torso2_2026-12-18_upper_body/batches"
TEST = [(T2 / "v3.7_modtest", SYN / "v3.7_2026-12-18_every_side_and_follow/batches/modtest/crops"),
        (T2 / "v3.6.2_modtest", SYN / "v3.6.2_2026-12-16_one_job_a_still/batches/modtest/crops"),
        (T1 / "v3.2_a", SYN / "v3.2_2026-12-08_camera_grid/batches/a/crops")]
VAL = [T2 / "v3.6_val1/crops", T1 / "v3.2_a/crops"]
MAINS, TORSOS = ("cls_v3.2_a_128", "cls_q_all_128"), ("cls_torso1_128", "cls_torso2_old_128", "cls_torso2_128")
PAIRS = (("cls_torso1_128", "cls_torso2_128"), ("cls_torso2_old_128", "cls_torso2_128"))
NAMES = ("target", "not_target", "cant_tell")
TOP, BOTTOM, MIN_H, DRAWS = .10, .58, 200, 2000


def ask(name, seed, pics, device):
    """people x (target, not target, can't tell)"""
    from ultralytics import YOLO
    m, out = YOLO(str(BOARD / name / f"seed{seed}/weights/best.pt")), []
    col = [next(i for i, n in m.names.items() if n == c) for c in NAMES]
    for k in range(0, len(pics), 128):
        out += [r.probs.data.cpu().numpy()[col] for r in m.predict(pics[k:k + 128], imgsz=128, device=device, verbose=False)]
    return np.array(out)


def read(folder):
    return [r for r in csv.DictReader(open(folder / "index.csv", encoding="utf-8")) if r["file"]]


def rendered(limit=None):
    people = []
    for t, w in TEST:
        whole = {r["file"]: r for r in read(w) if r["split"] == "test"}
        for r in read(t / "crops"):
            if r["split"] == "test" and r["file"] in whole and float(r["person_h_px"]) >= MIN_H:
                v = whole[r["file"]]
                a, b = t / "crops/test" / r["label"] / r["file"], w / "test" / v["label"] / v["file"]
                if a.exists() and b.exists():
                    people.append({"torso": str(a), "whole": str(b), "wearer": r["role"] == "target", "back": abs(float(r["heading_to_camera_deg"])) >= 120,
                                   "job": v.get("job", ""), "group": f"{w.parent.parent.parent.name}/{r['scene']}/{r['still']}", "role": r["role"]})
    return people[::max(1, len(people) // limit)] if limit else people


def real(limit=None):
    people = []
    for r in read(REAL):
        if r["split"] != "test" or float(r["height"]) < MIN_H or r["who"] not in ("wearer", "other"):
            continue
        p = REAL / "test" / r["label"] / r["file"]
        im = cv2.imread(str(p))
        if im is None:
            continue
        h = im.shape[0]
        people.append({"torso": square(im[int(round(TOP * h)):int(round(BOTTOM * h))]), "whole": square(im), "wearer": r["who"] == "wearer", "back": False, "job": "",
                       "group": f"{r['video']}/{int(r['second']) // 10}", "role": r["video"]})
    return people[::max(1, len(people) // limit)] if limit else people


def pair(main, torso):
    """called target by the node's rule; torso None: the main classifier alone"""
    m = main.argmax(1)
    return (m == 0) if torso is None else (m == 0) | ((m == 2) & (torso.argmax(1) == 0))


def change(A, B, keep, group, rng):
    """share called target, old and new, and the change with its range; A, B: one list of yes or no a run"""
    g = np.unique(group[keep], return_inverse=True)[1]
    n = np.bincount(g).astype(float)
    SA, SB = (np.array([np.bincount(g, weights=x[keep].astype(float), minlength=len(n)) for x in X]) for X in (A, B))
    a, b, d = SA.sum() / len(SA) / n.sum(), SB.sum() / len(SB) / n.sum(), []
    for _ in range(DRAWS):
        w = np.bincount(rng.integers(0, len(n), len(n)), minlength=len(n))
        i = rng.integers(0, len(SA), len(SA))                # run i of both sides: the same main classifier
        d.append(((SB[i] - SA[i]).mean(0) @ w) / (n @ w))
    k = np.sqrt(len(SA) / (len(SA) - 1))
    return a, b, b - a, *(b - a + k * (q - (b - a)) for q in np.percentile(d, (2.5, 97.5)))


def pick(name, out):
    good, bad = [], []
    for v in VAL:
        for r in read(v):
            if r["split"] == "val":
                (good if r["label"] == "target" else bad if r["label"] == "not_target" or r["target"] != "True" else []).append(str(v / "val" / r["label"] / r["file"]))
    best, lines = None, [f"{name}: validation crops {len(good)} of the wearer, {len(bad)} of others; the wearer found at 2% of others let through"]
    for s in range(1, 6):
        g, b = ask(name, s, good, 0)[:, 0], np.sort(ask(name, s, bad, 0)[:, 0])[::-1]
        f = float((g > b[int(.02 * len(b))]).mean())
        lines.append(f"  run {s}: {f:.1%}")
        if best is None or f > best[0]:
            best = (f, s)
    lines.append(f"PICKED run {best[1]}")
    print("\n".join(lines))
    Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8")


def score(out, device, trial):
    rng, lines = np.random.default_rng(1), []
    say = lambda t="": (print(t, flush=True), lines.append(t))  # noqa: E731
    torsos = [t for t in TORSOS if (BOARD / t / "seed5/weights/best.pt").exists()]
    for title, people in (("rendered test people, 200 px and taller", rendered(60 if trial else None)), ("REAL photos, 200 px and taller", real(60 if trial else None))):
        wearer, back, follow = (np.array([bool(p[k] == v) for p in people]) for k, v in (("wearer", True), ("back", True), ("job", "follow")))
        group = np.array([p["group"] for p in people])
        A = {(n, s): ask(n, s, [p["whole" if n in MAINS else "torso"] for p in people], device) for n in (*MAINS, *torsos) for s in range(1, 6)}
        parts = [("the wearer", wearer), ("strangers", ~wearer)]
        if title[0] == "r":
            parts[1:1] = [("the wearer from behind", wearer & back), ("  of them the follow's view", wearer & back & follow)]
        say(f"######## {title}: {wearer.sum()} of the wearer, {(~wearer).sum()} of strangers")
        say("torso classifier alone, called target, five runs: " + "; ".join(f"{t}: " + ", ".join(f"{n.strip()} {np.mean([(A[t, s].argmax(1) == 0)[k].mean() for s in range(1, 6)]):.1%}" for n, k in parts if k.any()) for t in torsos))
        for m in MAINS:
            say(f"-- main classifier {m}: called target by the pair")
            P = {t: [pair(A[m, s], A[t, s]) for s in range(1, 6)] for t in torsos} | {"no torso": [pair(A[m, s], None) for s in range(1, 6)]}
            for n, k in parts:
                if not k.any():
                    continue
                say(f"   {n} ({k.sum()}): " + "; ".join(f"{t} {np.mean([x[k].mean() for x in P[t]]):.1%}" for t in P))
                for old, new in PAIRS:
                    if old in P and new in P:
                        a, b, d, lo, hi = change(P[old], P[new], k, group, rng)
                        say(f"        {old} -> {new}: {100 * a:.1f}% -> {100 * b:.1f}%, change {100 * d:+.1f} ({100 * lo:.1f} to {100 * hi:.1f})")
        if title[0] == "r":
            for role in sorted({p["role"] for p in people if not p["wearer"]}):
                k = np.array([p["role"] == role for p in people])
                say(f"   strangers, {role} ({k.sum()}), torso alone called target: " + "; ".join(f"{t} {np.mean([(A[t, s].argmax(1) == 0)[k].mean() for s in range(1, 6)]):.1%}" for t in torsos))
    if not trial:
        Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8")


def test():
    y = np.array([[.8, .1, .1], [.1, .8, .1], [.1, .1, .8], [.1, .1, .8]])
    t = np.array([[.1, .8, .1], [.9, .05, .05], [.9, .05, .05], [.1, .8, .1]])
    assert pair(y, t).tolist() == [True, False, True, False] and pair(y, None).tolist() == [True, False, False, False]
    rng, g = np.random.default_rng(0), np.arange(600).astype(str)
    same = [rng.random(600) < .5 for _ in range(5)]
    up = [x | (rng.random(600) < .3) for x in same]
    k = np.ones(600, bool)
    a = change(same, same, k, g, rng)
    b = change(same, up, k, g, rng)
    assert a[2] == a[3] == a[4] == 0 and b[3] > .1 and abs(b[2] - .15) < .03, (a, b)
    print("ok")


if __name__ == "__main__":
    if "--of" in sys.argv:
        TORSOS = tuple(sys.argv[sys.argv.index("--of") + 1].split(","))
        PAIRS = tuple((TORSOS[0], t) for t in TORSOS[1:])
    dev = "cpu" if "cpu" in sys.argv else 0
    {"pick": lambda: pick(sys.argv[2], sys.argv[3]), "score": lambda: score(sys.argv[2], dev, "--try" in sys.argv), "test": test}[sys.argv[1]]()
