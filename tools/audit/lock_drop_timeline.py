"""Timeline around every lock drop in a folder of node vision logs (audit finding 79, 2026-12-09).

For each "drop" event in each run_*_vision.csv: every 0.5 s from 6 s before to 5.5 s after, the target's truth
(visible, facing in degrees, share covered), the locked track, and the track nearest the target's true box with its
evidence and the classifier's target / not target / can't tell scores.

Usage: python -I tools/audit/lock_drop_timeline.py <log folder>   (WSL folders as //wsl.localhost/Ubuntu-24.04/...)
"""
import csv, sys, glob, os
D = sys.argv[1]
def tgt(r):
    for part in r["truth"].split("|"):
        p = part.split(":")
        if p[0] == "target_blue":
            return dict(vis=int(p[1]), facing=float(p[6]), cov=float(p[7]), dist=float(p[8]), box=tuple(map(float, p[2:6])))
def trk(r):
    out = {}
    for part in r["tracks"].split("|"):
        if not part: continue
        p = part.split(":")
        out[int(p[0])] = dict(cx=float(p[1]), cy=float(p[2]), m=int(p[5]), e=float(p[6]), pt=float(p[7] or "nan"), pn=float(p[8] or "nan"), pc=float(p[9] or "nan"))
    return out
for f in sorted(glob.glob(os.path.join(D, "*_vision.csv"))):
    rows = list(csv.DictReader(open(f, newline="")))
    for i, r in enumerate(rows):
        if "drop" not in r["event"]: continue
        t0 = float(r["t_s"])
        print("==", os.path.basename(f), f"t={t0:.2f}", r["event"])
        nxt = -99
        for j in range(len(rows)):
            t = float(rows[j]["t_s"])
            if t < t0 - 6 or t > t0 + 5.5: continue
            if t < nxt: continue
            nxt = t + 0.5
            g = tgt(rows[j]); ts = trk(rows[j])
            # track nearest the target box centre
            near = ""
            if g and g["vis"]:
                cx = (g["box"][0] + g["box"][2]) / 2
                best = min(ts.items(), key=lambda kv: abs(kv[1]["cx"] - cx), default=None)
                if best and abs(best[1]["cx"] - cx) < 60:
                    k, v = best
                    near = f"trk{k} m{v['m']} E={v['e']:6.2f} t/n/c={v['pt']:.2f}/{v['pn']:.2f}/{v['pc']:.2f}"
            print(f"  {t - t0:+5.1f}s vis={g['vis']} face={g['facing']:5.0f} cov={g['cov']:.2f} lock={rows[j]['locked_id']:>3} {near} {rows[j]['event']}")
