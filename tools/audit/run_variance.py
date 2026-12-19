"""Why do training runs of one recipe differ on the real photos? (problem D19)   python -I tools/audit/run_variance.py [NAME ...]
From the saved answers of scoreboard entries (answers_seedN.npz; compare_versions.py makes them). The real photos measure; they pick nothing.
For each entry: the runs' scores by several measures, the test's own noise (crops drawn again by clip stretch), where the runs differ."""
import csv
import glob
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_versions as cv  # noqa: E402

S = str(cv.REPO / "sim/shirt_render/runs/audit/scoreboard") + "/"
REAL = "sources/downloads/real_2026-12-12/crops"
_, kind, group = cv.crops(REAL)
rows = [r for r in csv.DictReader(open(cv.REPO / REAL / "index.csv", encoding="utf-8")) if r["file"] and r["split"] == "test" and r["label"] in ("target", "not_target", "cant_tell")]
place = np.array([{"IMG_2642": "park", "IMG_2643": "playground", "IMG_2645": "parking lot"}.get(r["video"], "mall") for r in rows])
height = np.array([float(r["height"]) for r in rows])
W, O = kind == 1, kind == 0
FIX = [(k, cv.crops(v)[1]) for k, v in cv.RULES["fixed_tests"].items()]
logit = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / np.clip(1 - p, 1e-6, 1))  # noqa: E731


def cut(o, rate):
    return np.sort(o)[::-1][int(rate * len(o))]


def found(z, rate=.02, w=W, o=O):
    return 100 * np.mean(z[w] > cut(z[o], rate))


def auc(z, n=200000, rng=np.random.default_rng(0)):
    return 100 * np.mean(rng.choice(z[W], n) > rng.choice(z[O], n))


def fixed(Z, rate=.02):
    w = np.concatenate([Z[k][kd == 1] for k, kd in FIX])
    o = np.concatenate([Z[k][kd == 0] for k, kd in FIX])
    return 100 * np.mean(w > cut(o, rate))


def noise(z, n=300, rng=np.random.default_rng(1)):
    """sd of found at 2% when the real test is drawn again by clip stretch"""
    ids = np.unique(group, return_inverse=True)[1]
    out = []
    for _ in range(n):
        c = np.bincount(rng.integers(0, ids.max() + 1, ids.max() + 1), minlength=ids.max() + 1)[ids]
        i = np.repeat(np.arange(len(z)), c)
        out.append(found(z[i], w=W[i], o=O[i]))
    return np.std(out)


def one(name, detail):
    Z = [np.load(f) for f in sorted(glob.glob(f"{S}{name}/answers_seed*.npz"))]
    if len(Z) < 3:
        return
    R = [z["real 12-12"] for z in Z]
    f2, sd = [found(r) for r in R], lambda v: np.std(v, ddof=1)  # noqa: E731
    fx = [fixed(z) for z in Z]
    print(f"{name:26s} runs {len(Z)} | real found at 2%: {' '.join(f'{v:.0f}' for v in f2)} sd {sd(f2):4.1f} | rendered tests sd {sd(fx):3.1f} | test's own noise {np.mean([noise(r, 120) for r in R[:3]]):.1f}")
    if not detail:
        return
    print("  one line a run:  found at 1 / 2 / 5 / 10% of real others | wearer over a stranger (no cut-off) | answers over 0.5: wearer, others | found at the validation cut-off, others let in")
    for z, r in zip(Z, R):
        vc = cut(np.r_[z["val other"]], .02)
        print(f"    {' / '.join(f'{found(r, x):4.0f}' for x in (.01, .02, .05, .10))} | {auc(r):5.1f} | {100 * np.mean(r[W] > .5):4.0f} {100 * np.mean(r[O] > .5):4.1f} | {100 * np.mean(r[W] > vc):4.0f} {100 * np.mean(r[O] > vc):4.1f}   cut-off at 2% of real others {cut(r[O], .02):.2f}, of validation {vc:.2f}")
    for t, f in (("found at 1%", lambda r: found(r, .01)), ("found at 2%", found), ("found at 5%", lambda r: found(r, .05)), ("found at 10%", lambda r: found(r, .10)), ("wearer over a stranger", auc),
                 ("wearer answered over 0.5", lambda r: 100 * np.mean(r[W] > .5)), ("the wearer's middle answer, as log-odds", lambda r: np.median(logit(r[W]))), ("the others' top 2% answer, as log-odds", lambda r: logit(cut(r[O], .02)))):
        v = [f(r) for r in R]
        print(f"  spread between runs, {t}: sd {sd(v):.2f} (least {min(v):.1f}, most {max(v):.1f})")
    # the same crops, run against run: do the runs agree on who is who?
    L = np.array([logit(r) for r in R])
    cor = lambda m: np.mean([np.corrcoef(L[i][m], L[j][m])[0, 1] for i in range(len(L)) for j in range(i)])  # noqa: E731
    fw = np.concatenate([kd == 1 for _, kd in FIX])
    LF = np.array([logit(np.concatenate([z[k] for k, _ in FIX])) for z in Z])
    print(f"  the runs' answers agree, crop by crop (correlation): real wearer {cor(W):.2f}, real others {cor(O):.2f}; rendered wearer {np.mean([np.corrcoef(LF[i][fw], LF[j][fw])[0, 1] for i in range(len(LF)) for j in range(i)]):.2f}")
    # the strangers that set the cut-off: the same ones in every run?
    top = [set(np.where(O)[0][np.argsort(-r[O])[:75]]) for r in R]
    print(f"  the 75 real strangers answered highest: shared by two runs on average {np.mean([len(top[i] & top[j]) for i in range(len(top)) for j in range(i)]):.0f}; by place, a run: " + "; ".join(
        ", ".join(f"{p} {sum(place[i] == p for i in t)}" for p in ("mall", "park", "playground", "parking lot") if sum(place[i] == p for i in t)) for t in top))
    print("  found at 2%, by place (a run a column):")
    for p in ("mall", "park", "playground", "parking lot"):
        m = W & (place == p)
        print(f"    {p:12s} {m.sum():4d} crops: " + " ".join(f"{100 * np.mean(r[m] > cut(r[O], .02)):4.0f}" for r in R))
    for a, b in ((0, 150), (150, 400), (400, 9999)):
        m = W & (height >= a) & (height < b)
        print(f"    {a:4d}-{b:4d} px  {m.sum():4d} crops: " + " ".join(f"{100 * np.mean(r[m] > cut(r[O], .02)):4.0f}" for r in R))
    # how much of the spread is the cut-off: every run's wearer crops judged at every run's cut-off, as ranks among its own strangers
    q = np.array([[np.mean(r[O][None, :] >= r[W][:, None], 1)] for r in R])[:, 0]           # for each wearer crop: the share of strangers answered as high
    print("  share of the wearer's crops that beat all but 2% of the strangers: " + " ".join(f"{100 * np.mean(x < .02):.0f}" for x in q) + "; all but 0.5%: " + " ".join(f"{100 * np.mean(x < .005):.0f}" for x in q)
          + "; all but 20%: " + " ".join(f"{100 * np.mean(x < .2):.0f}" for x in q))


if __name__ != "__main__":
    sys.argv = sys.argv[:1]
names = sys.argv[1:] or (["cls_q_all_192"] if __name__ == "__main__" else [])
for n in names:
    one(n, True)
print()
for d in sorted(glob.glob(S + "cls_[pqv]*_1[29][28]")) if __name__ == "__main__" else []:
    if "soup" not in d:
        one(os.path.basename(d), False)
