"""Two checks for problem D19.   python tools/audit/epoch_average.py
1. Over every scoreboard entry with saved answers: do runs that stopped early (patience) lie further from their entry's mean on the real
   photos than runs that trained to the last epoch, where the learning rate has run down?
2. For runs trained with every epoch kept (cls_q_all_ep_192): the weights of a run's last epochs averaged into one model, scored like any other."""
import csv
import glob
import os
import re
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_versions as cv  # noqa: E402
from epoch_variance import S, SETS, score  # noqa: E402,F401
from run_variance import found  # noqa: E402

dev = {True: [], False: []}
rows = []
for d in sorted(glob.glob(S + "cls_*_1[29][28]")):
    A = sorted(glob.glob(d + "/answers_seed*.npz"))
    if "soup" in d or len(A) < 5:
        continue
    f = [found(np.load(a)["real 12-12"]) for a in A]
    n = []
    for a in A:
        r = d + "/seed" + re.search(r"seed(\d+)", os.path.basename(a))[1] + "/results.csv"
        n.append(sum(1 for _ in csv.DictReader(open(r))) if os.path.exists(r) else None)
    if None in n:
        continue
    full = max(n)
    for x, k in zip(f, n):
        dev[k == full].append(x - np.mean(f))
    if any(k < full for k in n) and any(k == full for k in n):
        rows.append((os.path.basename(d), np.mean([x for x, k in zip(f, n) if k == full]), np.mean([x for x, k in zip(f, n) if k < full]), sum(k < full for k in n)))
print("1. distance of a run from its recipe's mean on the real photos:")
for k, t in ((True, "trained to the last epoch"), (False, "stopped early")):
    print(f"   {t}: {len(dev[k])} runs, sd {np.std(dev[k]):.1f}, mean {np.mean(dev[k]):+.1f}")
print(f"   recipes with both kinds: {len(rows)}; runs to the end score higher on the real photos in {sum(a > b for _, a, b, _ in rows)} of them, by {np.mean([a - b for _, a, b, _ in rows]):+.1f} points on average")


def mean(paths, to):
    cks = [torch.load(p, map_location="cpu", weights_only=False) for p in paths]
    ms = [(c.get("ema") or c["model"]).float() for c in cks]
    sd = [m.state_dict() for m in ms]
    with torch.no_grad():
        ms[0].load_state_dict({k: (torch.stack([s[k] for s in sd]).mean(0) if sd[0][k].is_floating_point() else sd[0][k]) for k in sd[0]})
    cks[0]["model"], cks[0]["ema"] = ms[0].half(), None
    torch.save(cks[0], to)


print("2. a run's last epochs averaged into one model: real photos, rendered tests (kept epoch: real, rendered)")
E = S + os.environ.get("EPOCH_ENTRY", "cls_q_all_ep_192")
out = []
for d in sorted(glob.glob(E + "/seed*/finished.json")):
    d = os.path.dirname(d)
    ep = sorted(glob.glob(d + "/weights/epoch*.pt"), key=lambda p: int(re.search(r"epoch(\d+)", p)[1]))
    _, rb, _, fb = score(d + "/weights/best.pt")
    line = f"   run {re.search(r'seed(\d+)', d)[1]} ({len(ep)} epochs): kept {rb:.1f}, {fb:.1f}"
    for k in (4, 8):
        to = d + f"/weights/mean_last{k}.pt"
        mean(ep[-k:], to)
        _, r, _, f = score(to)
        line += f" | last {k} averaged {r:.1f}, {f:.1f}"
        if k == 8:
            out.append((rb, r, fb, f))
    print(line, flush=True)
if len(out) > 1:
    o = np.array(out)
    print(f"   over {len(o)} runs: kept epoch real {o[:, 0].mean():.1f} (sd {o[:, 0].std(ddof=1):.1f}, {o[:, 0].min():.0f} to {o[:, 0].max():.0f}); last 8 averaged {o[:, 1].mean():.1f} (sd {o[:, 1].std(ddof=1):.1f}, {o[:, 1].min():.0f} to {o[:, 1].max():.0f}); "
          f"rendered {o[:, 2].mean():.1f} and {o[:, 3].mean():.1f}")
