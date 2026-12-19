"""How a training run moves on the real photos from epoch to epoch (problem D19).   python tools/audit/epoch_variance.py [ENTRY] [SEED ...]
ENTRY: a scoreboard entry trained with save_period 1 (default cls_q_all_ep_192). For every kept epoch: the validation accuracy the library
picks the best epoch by (results.csv), the wearer found at 2% of others on the fixed rendered tests and on the real photos, and without a
cut-off. Then: the kept epoch against the last one, and the same seed's earlier run (cls_q_all_192) against this one. The real photos pick nothing."""
import os

# two threads: unbounded, the scoring took 24 threads beside flights while the guard knew of 2 (2026-12-19)
for _k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_k, "2")
os.environ.setdefault("ANSWER_THREADS", "2")

import csv
import glob
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_versions as cv  # noqa: E402
from fast_answers import target_answers  # noqa: E402
from run_variance import FIX, O, W, auc, cut, found, logit  # noqa: E402

S = str(cv.REPO / "sim/shirt_render/runs/audit/scoreboard") + "/"
entry = sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else os.environ.get("EPOCH_ENTRY", "cls_q_all_ep_192")
size = int(entry.rsplit("_", 1)[1])
SETS = {"real": cv.crops("sources/downloads/real_2026-12-12/crops")[0], **{k: cv.crops(v)[0] for k, v in cv.RULES["fixed_tests"].items()}}


def score(w):
    z = target_answers(w, size, SETS)
    fw = np.concatenate([z[k][kd == 1] for k, kd in FIX])
    fo = np.concatenate([z[k][kd == 0] for k, kd in FIX])
    return z["real"], found(z["real"]), auc(z["real"]), 100 * np.mean(fw > cut(fo, .02))


def main():
    seeds = sys.argv[2:] or sorted(re.search(r"seed(\d+)", d)[1] for d in glob.glob(f"{S}{entry}/seed*/finished.json"))
    late = {}
    for s in seeds:
        d = f"{S}{entry}/seed{s}"
        acc = [float(r[next(k for k in r if "accuracy_top1" in k)]) for r in csv.DictReader(open(d + "/results.csv"))]
        E = sorted(glob.glob(d + "/weights/epoch*.pt"), key=lambda p: int(re.search(r"epoch(\d+)", p)[1]))
        rows = [(int(re.search(r"epoch(\d+)", p)[1]), *score(p)[1:]) for p in E]
        print(f"run {s}: epoch, validation accuracy, rendered tests, real photos, real without cut-off")
        for e, r, a, f in rows:
            print(f"   {e + 1:3d}  {100 * acc[e] if e < len(acc) else 0:5.1f}  {f:5.1f}  {r:5.1f}  {a:5.1f}")
        zb, rb, ab, fb = score(d + "/weights/best.pt")
        zl, rl, al, fl = score(d + "/weights/last.pt")
        real = [r for e, r, a, f in rows if e >= 5]
        late[s] = real
        print(f"   kept (best by validation; the last of equal ones, epoch {len(acc) - int(np.argmax(acc[::-1]))}): real {rb:.1f}, rendered {fb:.1f}; last: real {rl:.1f}, rendered {fl:.1f}; from epoch 6 on the real score runs from {min(real):.1f} to {max(real):.1f} "
              f"(sd {np.std(real, ddof=1):.1f}), epoch to the next it moves by {np.mean(np.abs(np.diff(real))):.1f} on average; validation accuracy over those epochs {100 * min(acc[5:]):.1f} to {100 * max(acc[5:]):.1f}")
        old = f"{S}cls_q_all_192/answers_seed{s}.npz"
        if entry == "cls_q_all_ep_192" and os.path.exists(old):
            zo = np.load(old)["real 12-12"]
            print(f"   the same seed trained on 2026-12-18: real {found(zo):.1f}; this time {rb:.1f}; the two runs' answers agree crop by crop {np.corrcoef(logit(zo), logit(zb))[0, 1]:.2f} (two different seeds: about 0.7)", flush=True)
    if len(late) > 1:
        inside = np.mean([np.var(v, ddof=1) for v in late.values()])
        between = np.var([np.mean(v) for v in late.values()], ddof=1)
        print(f"\nover {len(late)} runs, epochs 6 to the end: inside a run the real score varies with sd {inside ** .5:.1f}; the runs' own levels differ with sd {between ** .5:.1f}")


if __name__ == "__main__":
    main()
