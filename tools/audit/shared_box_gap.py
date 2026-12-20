"""How often a stranger's crop is taken for the wearer, by how much of the WEARER's box lies in it (row 3 of the next data version).
    python -I tools/audit/shared_box_gap.py NAME [NAME ...]        scoreboard entries with saved answers (compare_versions.py makes them)
Real crops of 2026-12-12: the share of the stranger's box covered by the wearer's box of the same frame (labels.csv), and by anybody else's.
Rendered module tests: target_share of the index (pixels of the wearer in the box). Cut-off of each run: 2% of its validation others."""
import csv
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import compare_versions as cv
from scoreboard import OUT, models

F = lambda v: float(v or 0)  # noqa: E731


def rows_of(folder):
    r = [r for r in csv.DictReader(open(cv.REPO / folder / "index.csv", encoding="utf-8"))
         if r["file"] and r["split"] == "test" and r["label"] in ("target", "not_target", "cant_tell")]
    assert len(r) == len(cv.crops(folder)[0])
    return r


def cover(a, b):
    """Share of box a that lies under box b."""
    w, h = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    return max(0, w) * max(0, h) / max(1e-6, (a[2] - a[0]) * (a[3] - a[1]))


def real_shares(rows):
    frames = defaultdict(list)
    for r in csv.DictReader(open(cv.REPO / "sources/downloads/real_2026-12-12/labels.csv", encoding="utf-8")):
        frames[r["video"], r["second"]].append((r["id"], r["who"], [F(r[k]) for k in ("x1", "y1", "x2", "y2")]))
    out = []
    for r in rows:
        me = r["file"].rsplit(".", 1)[0]
        near = frames[r["video"], r["second"]]
        box = next(b for i, _, b in near if i.rsplit(".", 1)[0] == me)
        by = lambda who: max([cover(box, b) for i, w, b in near if i.rsplit(".", 1)[0] != me and (w == "wearer") == who], default=0.0)  # noqa: E731
        out.append((by(True), by(False)))
    return np.array(out)


def main():
    sets = cv.all_sets()
    real = rows_of(sets["real 12-12"])
    share = real_shares(real)
    who = np.array([r["who"] for r in real])
    mod = {k: rows_of(sets[k]) for k in ("module test", "module test 3.7")}
    for name in sys.argv[1:]:
        ans = cv.answers(name)
        cuts = [np.sort(z["val other"])[::-1][int(.02 * len(z["val other"]))] for z in ans]
        print(f"\n{name}: {len(ans)} models; let in over each one's own cut-off")
        acc = np.mean([z["real 12-12"] > c for z, c in zip(ans, cuts)], 0)
        o = who == "other"
        for lab, sel in (("no other box on it", o & (share.max(1) < .001)), ("another stranger over 20%, wearer under 5%", o & (share[:, 1] > .2) & (share[:, 0] < .05)),
                         ("wearer 0.1 to 20%", o & (share[:, 0] >= .001) & (share[:, 0] < .2)), ("wearer 20 to 50%", o & (share[:, 0] >= .2) & (share[:, 0] < .5)),
                         ("wearer 50% and more", o & (share[:, 0] >= .5))):
            vids = defaultdict(float)
            for i in np.where(sel)[0]:
                vids[real[i]["video"]] += acc[i]
            print(f"  real      {lab:44s} {sel.sum():5d} crops  {100 * acc[sel].mean() if sel.any() else 0:5.1f}%   let in, by clip: " + ", ".join(f"{k[-4:]} {v:.1f}" for k, v in vids.items() if v))
        a = np.concatenate([np.mean([z[k] > c for z, c in zip(ans, cuts)], 0) for k in mod])
        rr = [r for k in mod for r in mod[k]]
        st = np.array([F(r["target_share"]) for r in rr])
        o = np.array([r["target"] == "False" for r in rr])
        for lab, sel in (("no wearer", o & (st == 0)), ("wearer under 5%", o & (st > 0) & (st < .05)), ("wearer 5 to 10%", o & (st >= .05) & (st < .1)), ("wearer 10% and more", o & (st >= .1))):
            print(f"  rendered  {lab:44s} {sel.sum():5d} crops  {100 * a[sel].mean():5.1f}%")


main()
