"""Row 3's rendered test: strangers' crops holding a piece of the wearer, let in over each model's own cut-off (2% of its validation others).
    python -I tools/audit/shared_box_rendered.py NAME [NAME ...]         the first is what the others are compared with
Parts: A, the module tests' strangers whose box is 10% or more wearer; B, the strangers of shared_crops/ with some of the wearer (kept from the
test splits by the shared-crop rule); beside them the wearer's crops with somebody on them (found, must not fall). Range: 4,000 draws of stills and runs."""
import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_versions as cv
from fast_answers import target_answers
from scoreboard import SR, models

F = lambda v: float(v or 0)  # noqa: E731
BATCHES = [SR / "synthetic_data" / p for p in ("v3.6_2026-12-15_real_look_and_cover/batches/pilot1", "v3.6_2026-12-15_real_look_and_cover/batches/neartest1",
                                               "v3.6.2_2026-12-16_one_job_a_still/batches/modtest", "v3.7_2026-12-18_every_side_and_follow/batches/modtest")]


def gather():
    S = {"A strangers, wearer 10% and more": [], "B strangers, shared crops": [], "  of B, the stranger the larger": [], "wearer, somebody over 10%": []}
    for b in BATCHES:
        for r in csv.DictReader(open(b / "crops" / "index.csv", encoding="utf-8")):
            if r["split"] != "test":
                continue
            kept, t = bool(r["file"]), F(r.get("target_share"))
            name = f"{r['scene']}__{r['still']}__{r['body']}.jpg"
            still = f"{b.parent.parent.name}/{b.name}/{r['scene']}/{r['still']}"
            if r["target"] == "False" and kept and t >= .1:
                S["A strangers, wearer 10% and more"].append((b / "crops" / "test" / r["label"] / r["file"], still))
            if r["target"] == "False" and r["reason"] == "shared crop" and t > 0:
                S["B strangers, shared crops"].append((b / "shared_crops" / name, still))
                if F(r["own_share"]) > t:
                    S["  of B, the stranger the larger"].append((b / "shared_crops" / name, still))
            if r["target"] == "True" and kept and r["label"] == "target" and F(r["top_other_share"]) >= .1:
                S["wearer, somebody over 10%"].append((b / "crops" / "test" / "target" / r["file"], still))
    S["THE MARK: A, and B's larger strangers"] = S["A strangers, wearer 10% and more"] + S["  of B, the stranger the larger"]
    S["A and all of B"] = S["A strangers, wearer 10% and more"] + S["B strangers, shared crops"]
    return S


def main():
    S = gather()
    miss = [p for v in S.values() for p, _ in v if not p.exists()]
    assert not miss, miss[:3]
    rng, res = np.random.default_rng(3), {}
    for name in sys.argv[1:]:
        ans = cv.answers(name)
        cuts = [np.sort(z["val other"])[::-1][int(.02 * len(z["val other"]))] for z in ans]
        runs = [m for m in models(name) if m[1].exists()]
        res[name] = [{k: v > c for k, v in target_answers(w, s, {k: [p for p, _ in v] for k, v in S.items()}).items()} for (_, w, s, _), c in zip(runs, cuts)]
        print(f"\n{name}: {len(runs)} models, cut-offs {min(cuts):.2f} to {max(cuts):.2f}")
        for k, v in S.items():
            each = [100 * a[k].mean() for a in res[name]]
            line = f"  {k:36s} {len(v):4d} crops  {np.mean(each):5.1f}%  (runs {', '.join(f'{e:.0f}' for e in each)})"
            if name != sys.argv[1]:
                g = np.unique([s for _, s in v], return_inverse=True)[1]
                A, B = (np.array([a[k] for a in res[n]], float) for n in (sys.argv[1], name))
                d = []
                for _ in range(4000):
                    w = np.bincount(rng.integers(0, g.max() + 1, g.max() + 1), minlength=g.max() + 1)[g]
                    if w.sum():
                        d.append(100 * np.average(B[rng.integers(0, len(B), len(B))].mean(0) - A[rng.integers(0, len(A), len(A))].mean(0), weights=w))
                lo, hi = np.percentile(d, [2.5, 97.5])
                line += f"   change {np.mean(each) - 100 * A.mean():+.1f} ({lo:+.1f} to {hi:+.1f})"
            print(line)


main()
