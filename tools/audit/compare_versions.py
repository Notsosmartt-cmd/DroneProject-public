"""Is one trained version better than another, or is the difference chance? (the rules: sim/shirt_render/compare_rules.json)

    python -I tools/audit/compare_versions.py OLD NEW [NEW ...] [--full]     names as scoreboard.py's, e.g. cls_v3.3_pilot1_192
    python -I tools/audit/compare_versions.py --test                         checks the statistics on made-up models

1. The judge is the fixed rendered tests together (versions 3.1, 3.2 and 3.3), the same crops for every version. A version's
   own pilot test is not in it. The real crops are reported beside it: they never pass, pick or tune anything, but a clear loss
   on them (the whole range below zero) blocks a version (the owner, 2026-12-18; from version 3.7 on).
2. Versions are compared at the same wrong-accept rate (2%): each training run's cut-off is set on the test itself so that
   2% of the crops of OTHER people are accepted, and the share of the wearer's crops found there is compared. The cut-off
   the version would really fly with (picked on its own validation crops at the same 2%) is reported with what it gives.
3. Every number has a 95% range: training runs are drawn again, and whole stills (real footage: 10 s stretches of a clip),
   since crops of one picture are not independent. Both versions are read on the same drawn stills.
4. The verdict: "better" or "worse" only when the range leaves out zero AND the change is at least 7 points (a pilot), or 3
   points with --full (a full batch of about 2,000 stills and 10 runs a side). A change of 3 points or more that does not
   get there is a close call: 10 runs a side. Anything else is "not proven".
Run it through a lane of tools/heavy_guard.py: the first time it scores about 8,000 crops a training run on the processor.
Answers are kept in runs/audit/scoreboard/NAME/answers_seedN.npz (made again when the weights or the crops change).
"""
import csv
import hashlib
import json
import os
import re
import sys
from pathlib import Path

os.environ.setdefault("YOLO_OFFLINE", "True")
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
RULES = json.loads((REPO / "sim/shirt_render/compare_rules.json").read_text())


def crops(folder):
    """(paths, kind, group): kind 1 the wearer's crops labelled target, 0 another person's, -1 neither (the wearer, can't tell)."""
    folder, paths, kind, group = REPO / folder, [], [], []
    for r in csv.DictReader(open(folder / "index.csv", encoding="utf-8")):
        if not r["file"] or r["split"] != "test" or r["label"] not in ("target", "not_target", "cant_tell"):
            continue
        # real crops: "both" (the wearer and somebody else) and "unsure" are nobody's wrong accept; 2026-12-03 shows only the wearer
        wearer = r["target"] == "True" if "target" in r else r["who"] != "other"
        paths.append(folder / r["split"] / r["label"] / r["file"])
        kind.append(1 if r["label"] == "target" else -1 if wearer else 0)
        if "still" in r:
            group.append(f"{r['scene']}/{r['still']}")
        elif r.get("second"):
            group.append(f"{r['video']}/{int(float(r['second'])) // 10}")
        else:                                              # 2026-12-03: clip and frame number, 30 frames a second
            clip, frame = re.match(r"(.+)_(\d+)", Path(r["file"]).stem).groups()
            group.append(f"{clip}/{int(frame) // 300}")
    return paths, np.array(kind), np.array(group)


def all_sets():
    """The fixed tests, the real crops and, once it has been rendered, the module test (one part for each job)."""
    return {**RULES["fixed_tests"], **RULES["real_tests"], **{k: v for k, v in RULES.get("module_tests", {}).items() if (REPO / v / "index.csv").exists()}}


def jobs_of(folder):
    """Each crop's job, in the order of crops()."""
    return np.array([r.get("job", "") for r in csv.DictReader(open(REPO / folder / "index.csv", encoding="utf-8"))
                     if r["file"] and r["split"] == "test" and r["label"] in ("target", "not_target", "cant_tell")])


def answers(name):
    """For each training run: {set: p(target)}, and the cut-off picked on the version's own validation crops."""
    from scoreboard import OUT, models
    sets = all_sets()
    files = {k: crops(v)[0] for k, v in sets.items()}
    out = []
    for seed, weights, imgsz, val in models(name):
        if not weights.exists():
            continue
        v = {k: sorted((val / "val").glob(f"{k}/*.jpg")) for k in ("target", "not_target")}
        # "can't tell" of other people counts as a wrong accept too; the index says who they are
        rows = [r for r in csv.DictReader(open(val / "index.csv")) if r["split"] == "val" and r["file"] and r["label"] == "cant_tell" and r["target"] != "True"]
        v["cant_tell"] = [val / "val" / "cant_tell" / r["file"] for r in rows]
        everything = {**files, "val target": v["target"], "val other": v["not_target"] + v["cant_tell"]}
        part = lambda keys: hashlib.sha256((str(weights.stat().st_mtime_ns) + "".join(f"{p}{p.stat().st_size}" for k in keys for p in everything[k])).encode()).hexdigest()  # noqa: E731
        first = [k for k in everything if k not in RULES.get("module_tests", {})]       # answers kept before a module test existed stay good
        key, later, kept = part(first), [k for k in everything if k not in first], {}
        cache = OUT / name / f"answers_seed{seed}.npz"
        if cache.exists():
            z = np.load(cache)
            if str(z["key"]) == key:
                kept = {k: z[k] for k in first} | {k: z[k] for k in later if f"key {k}" in z and str(z[f"key {k}"]) == part([k])}
            if len(kept) == len(everything):
                out.append(kept)
                continue
        import torch
        from ultralytics import YOLO
        torch.set_num_threads(4)
        m, a = YOLO(str(weights)), dict(kept)
        target = next(i for i, n in m.names.items() if n == "target")
        for k, ps in everything.items():
            if k in a:
                continue
            p = []
            for i in range(0, len(ps), 64):
                p += [float(r.probs.data[target]) for r in m.predict([str(x) for x in ps[i:i + 64]], imgsz=imgsz, device="cpu", verbose=False)]
            a[k] = np.array(p)
        np.savez(cache, key=key, **{f"key {k}": part([k]) for k in later}, **a)
        print("answers", name, seed, flush=True)
        out.append(a)
    if not out:
        sys.exit(f"{name}: no trained runs")
    return out


def found_at(p, w, wearer, other, rate):
    """Share of the wearer's crops found when the cut-off lets through `rate` of the other people's crops (w: weights)."""
    o = np.argsort(-p[other], kind="stable")
    ws = w[other][o]
    total = ws.sum()
    over = np.searchsorted(np.cumsum(ws), rate * total, side="right")
    cut = p[other][o][over] if over < len(o) else -1.0     # the first other crop that must be refused
    return float((w[wearer] * (p[wearer] > cut)).sum() / max(w[wearer].sum(), 1e-9))


def compare(A, B, kind, group, rate, rng, n):
    """A, B: lists of p(target), one a run. Returns found share of each, the change, and their ranges."""
    wearer, other = np.where(kind == 1)[0], np.where(kind == 0)[0]
    one = np.ones(len(kind))
    a0, b0 = (np.mean([found_at(p, one, wearer, other, rate) for p in X]) for X in (A, B))
    ids = np.unique(group, return_inverse=True)[1]
    a, b = np.empty(n), np.empty(n)
    for i in range(n):
        w = np.bincount(rng.integers(0, ids.max() + 1, ids.max() + 1), minlength=ids.max() + 1)[ids].astype(float)
        a[i] = np.mean([found_at(A[k], w, wearer, other, rate) for k in rng.integers(0, len(A), len(A))])
        b[i] = np.mean([found_at(B[k], w, wearer, other, rate) for k in rng.integers(0, len(B), len(B))])
    q = [(1 - RULES["confidence"]) / 2 * 100, (1 + RULES["confidence"]) / 2 * 100]
    # drawing k runs out of k makes their spread too small by sqrt((k-1)/k); widen about the middle by the larger of the two
    k = min(len(A), len(B))
    wide = np.sqrt(k / (k - 1)) if k > 1 else 1.0
    r = lambda x, m: [float(m + wide * (v - m)) for v in np.percentile(x, q)]  # noqa: E731
    return {"old": a0, "old range": r(a, a0), "new": b0, "new range": r(b, b0), "change": b0 - a0, "change range": r(b - a, b0 - a0)}


def verdict(c, runs, full):
    least = RULES["least_gain_full"] if full else RULES["least_gain_pilot"]
    lo, hi = c["change range"]
    clear = lo > 0 or hi < 0
    if min(runs) < RULES["seeds"]:
        return f"not proven: fewer than {RULES['seeds']} training runs"
    if full and min(runs) < RULES["seeds_close_call"]:
        return f"not proven: a full comparison needs {RULES['seeds_close_call']} runs a side"
    if clear and abs(c["change"]) >= least:
        return "BETTER" if c["change"] > 0 else "WORSE"
    if abs(c["change"]) >= RULES["close_call"] and min(runs) < RULES["seeds_close_call"]:
        return f"not proven, a close call: train {RULES['seeds_close_call']} runs a side"
    return "not proven" + ("; a small gain needs a full batch" if clear and not full else "")


def real_block(c, runs):
    """What the real photos say about the new version (rules: real_photos_block): they can block it, never pass it."""
    if not RULES.get("real_photos_block", {}).get("on"):
        return "not asked"
    if min(runs) < RULES["seeds"]:
        return f"cannot say: fewer than {RULES['seeds']} training runs"
    return "BLOCKED: a clear loss on the real photos" if c["change range"][1] < 0 else "no clear loss on the real photos"


def test():
    rng, ok = np.random.default_rng(1), True
    kind = np.r_[np.ones(400, int), np.zeros(1500, int)]
    group = np.r_[np.arange(400), np.arange(1500) % 500].astype(str)

    def runs(shift, spread=0.15, k=5):
        hard = np.random.default_rng(7).normal(0, 1, 1900)          # the same crops are hard for every model
        return [hard * 0.7 + rng.normal(0, 0.7, 1900) + np.where(kind == 1, 2.9 + shift + rng.normal(0, spread), 0) for _ in range(k)]
    got = []
    for _ in range(60):
        c = compare(runs(0), runs(0), kind, group, 0.02, rng, 300)
        got.append((c["change range"][0] > 0 or c["change range"][1] < 0, verdict(c, (5, 5), False) in ("BETTER", "WORSE")))
    false_range, false_call = (np.mean([g[i] for g in got]) for i in (0, 1))
    print(f"two equal models: range leaves out zero in {false_range:.0%} of 60 tries (about 5% wanted), called better or worse in {false_call:.0%}")
    ok &= false_range <= 0.15 and false_call <= 0.05
    big = [verdict(compare(runs(0), runs(0.7), kind, group, 0.02, rng, 300), (5, 5), False) for _ in range(20)]
    worse = [verdict(compare(runs(0.7), runs(0), kind, group, 0.02, rng, 300), (5, 5), False) for _ in range(20)]
    print("a large gain called better:", big.count("BETTER"), "of 20; a large loss called worse:", worse.count("WORSE"), "of 20")
    ok &= big.count("BETTER") >= 17 and worse.count("WORSE") >= 17
    p = np.r_[np.full(10, 0.9), np.linspace(0, 0.89, 100)]
    k = np.r_[np.ones(10, int), np.zeros(100, int)]
    ok &= found_at(p, np.ones(110), np.where(k == 1)[0], np.where(k == 0)[0], 0.02) == 1.0
    p[50:] = 0.95                                                  # 60 of 100 others above every wearer crop
    ok &= found_at(p, np.ones(110), np.where(k == 1)[0], np.where(k == 0)[0], 0.02) == 0.0
    small = {"change": 0.04, "change range": [0.01, 0.07]}
    ok &= verdict(small, (5, 5), False).startswith("not proven, a close call") and verdict(small, (10, 10), False).startswith("not proven; a small") and verdict(small, (10, 10), True) == "BETTER"
    loss, unclear, gain = ({"change": a, "change range": r} for a, r in ((-0.02, [-0.04, -0.001]), (-0.06, [-0.13, 0.01]), (0.10, [0.05, 0.15])))
    ok &= real_block(loss, (5, 5)).startswith("BLOCKED") and not any(real_block(c, (5, 5)).startswith("BLOCKED") for c in (unclear, gain)) and real_block(loss, (4, 5)).startswith("cannot say")
    print("all ok" if ok else "FAILED")
    sys.exit(0 if ok else 1)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    full = "--full" in sys.argv
    if "--test" in sys.argv:
        test()
    if len(args) < 2:
        sys.exit(__doc__)
    from scoreboard import OUT
    sets = all_sets()
    info = {k: crops(v)[1:] for k, v in sets.items()}
    groups = {"fixed rendered tests (the judge)": list(RULES["fixed_tests"]), "real photos (beside it)": list(RULES["real_tests"])}
    ans = {n: answers(n) for n in args}
    rate, old = RULES["wrong_accept_rate"], args[0]
    pct = lambda v: f"{100 * v:5.1f}%"  # noqa: E731
    rg = lambda r: f"({100 * r[0]:.0f} to {100 * r[1]:.0f})"  # noqa: E731
    for new in args[1:]:
        res = {"old": old, "new": new, "full": full, "rules": RULES, "runs": [len(ans[old]), len(ans[new])]}
        print(f"\n{old} -> {new}; {len(ans[old])} and {len(ans[new])} training runs; wearer's crops found when {rate:.0%} of other people's are accepted")
        for g, names in groups.items():
            kind = np.concatenate([info[k][0] for k in names])
            grp = np.concatenate([np.char.add(k + "/", info[k][1]) for k in names])
            P = {n: [np.concatenate([a[k] for k in names]) for a in ans[n]] for n in (old, new)}
            c = compare(P[old], P[new], kind, grp, rate, np.random.default_rng(0), RULES["bootstrap"])
            res[g] = c
            print(f"  {g}: {int((kind == 1).sum())} wearer, {int((kind == 0).sum())} other, {len(np.unique(grp))} pictures or stretches")
            print(f"      {pct(c['old'])} {rg(c['old range'])} -> {pct(c['new'])} {rg(c['new range'])}   change {100 * c['change']:+.1f} points {rg(c['change range'])}")
            for n in (old, new):                                   # with the cut-off it would fly with
                f, w = [], []
                for a, p in zip(ans[n], P[n]):
                    cut = np.sort(a["val other"])[::-1][int(rate * len(a["val other"]))]
                    f.append((p[kind == 1] > cut).mean())
                    w.append((p[kind == 0] > cut).mean())
                res[g][f"own cut-off, {n}"] = {"found": f, "wrong accepts": w}
                print(f"      own cut-off, {n}: found {pct(np.mean(f))} ({100 * min(f):.0f} to {100 * max(f):.0f} between runs), wrong accepts {pct(np.mean(w))} ({100 * min(w):.1f} to {100 * max(w):.1f})")
        for k in (k for k in sets if k in RULES.get("module_tests", {})):
            kind, grp, job = *info[k], jobs_of(sets[k])
            print(f"  {k}, by job (cut-off: 2% of other people over the whole of it):")
            for j in ["all", *sorted(set(job))]:
                kj = np.where((job == j) | (j == "all") | (kind != 1), kind, -1)        # the wearer's crops of this job against everybody else
                c = compare([a[k] for a in ans[old]], [a[k] for a in ans[new]], kj, grp, rate, np.random.default_rng(0), RULES["bootstrap"] // 4)
                res[f"{k}: {j}"] = c
                print(f"      {j:7s} {int((kj == 1).sum()):4d} wearer  {pct(c['old'])} -> {pct(c['new'])}   change {100 * c['change']:+.1f} points {rg(c['change range'])}")
        res["verdict"] = verdict(res["fixed rendered tests (the judge)"], res["runs"], full)
        res["real photos"] = real_block(res["real photos (beside it)"], res["runs"])
        print("  VERDICT:", res["verdict"])
        print("  REAL PHOTOS:", res["real photos"])
        (OUT / new / f"compare_with_{old}.json").write_text(json.dumps(res, indent=1, default=lambda x: [float(v) for v in x] if hasattr(x, "__iter__") else float(x)))


if __name__ == "__main__":
    main()
