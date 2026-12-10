"""Score slow-follow runs against the simulation's truth (STAGED_PLAN Stage 5, simulated; added 2026-12-08).

    python3 -I tools/score_follow.py [--min-s 170] [--standoff 9] [--band 3 | --band-lo 6 --band-hi 12] [--min-dist 4] run_<stamp>.csv [...]
    (node/tests/follow_test.sh passes the band and the floor of the flight profile's rung, sim/flight_profile.json)

Reads each node log and its vision log, as tools/score_vision.py does, and adds:
  flown m     distance the drone moved over the ground while tracking (PX4 local position in the node log)
  dist        the target's true distance (along the drone's nose, from tools/truth_bridge.py) on frames where the
              node saw it, from --settle s after Offboard: minimum and maximum; and, from the first frame with the
              target inside the band ("in band after s"), the median and the share inside the band
  est err     median |node range estimate - true distance| on frames with an estimate, and the share of frames with
              one (frames where the two estimates disagreed have none)
A run passes when it lasts --min-s without stopping, flies 50 m or more, keeps the target within 0.4 of centre after
lock-on (score_vision's rule), has no switch to another figure, never has the target nearer than --min-dist, and keeps
the distance within the band for 90% or more of the frames.
"""
import argparse
import csv
import math
import os
import statistics
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score_vision import score_run  # noqa: E402


def target_dist(cell, target):
    for item in filter(None, cell.split("|")):
        p = item.split(":")
        if p[0] == target and len(p) > 8:
            return float(p[8]), p[1] == "1"
    return None, False


def follow_metrics(node_csv, target, settle_s, lo, hi):
    with open(node_csv, newline="") as f:
        rows = list(csv.DictReader(f))
    with open(node_csv[:-4] + "_vision.csv", newline="") as f:
        vis = {int(r["seq"]): r for r in csv.DictReader(f)}
    active = [r for r in rows if r["state"] in ("tracking", "lost", "holding")]
    if not active:
        return None
    t0 = float(active[0]["t_s"])
    flown, last = 0.0, None
    for r in active:
        if not r["north_m"]:
            continue
        p = (float(r["north_m"]), float(r["east_m"]))
        if last is not None:
            flown += math.dist(p, last)
        last = p
    dists, times, errs, frames, with_est, seen_frames = [], [], [], 0, 0, set()
    for r in active:
        if r["state"] != "tracking" or float(r["t_s"]) - t0 < settle_s or not r["frame_id"]:
            continue
        seq = int(r["frame_id"])
        if seq in seen_frames or seq not in vis:
            continue
        seen_frames.add(seq)
        d, visible = target_dist(vis[seq]["truth"], target)
        if d is None:
            continue
        dists.append(d)
        times.append(float(r["t_s"]) - t0)
        frames += 1
        if r["range_m"]:
            with_est += 1
            errs.append(abs(float(r["range_m"]) - d))
    # The band is judged from the moment the drone first has the target inside it (a follow that starts 30 m away
    # spends its first seconds closing in); the floor and the median are over every frame after the settle time.
    first = next((k for k, d in enumerate(dists) if lo <= d <= hi), None)
    held = dists[first:] if first is not None else []
    inside = sum(lo <= d <= hi for d in held)
    return dict(flown=flown, d50=statistics.median(dists) if dists else float("nan"),
                dmin=min(dists, default=float("nan")), dmax=max(dists, default=float("nan")),
                inside=inside / len(held) if held else 0.0, arrive=times[first] if first is not None else float("nan"),
                d50_held=statistics.median(held) if held else float("nan"),
                err=statistics.median(errs) if errs else float("nan"), est_share=with_est / frames if frames else 0.0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--target", default="target_blue")
    ap.add_argument("--min-s", type=float, default=170.0)
    ap.add_argument("--standoff", type=float, default=9.0)
    ap.add_argument("--band", type=float, default=3.0)
    ap.add_argument("--band-lo", type=float, default=None, help="the band's near edge, m (default: standoff - band)")
    ap.add_argument("--band-hi", type=float, default=None, help="the band's far edge, m (default: standoff + band)")
    ap.add_argument("--min-dist", type=float, default=4.0)
    ap.add_argument("--min-flown", type=float, default=50.0)
    ap.add_argument("--settle", type=float, default=10.0)
    ap.add_argument("csv", nargs="+")
    a = ap.parse_args()
    lo = a.standoff - a.band if a.band_lo is None else a.band_lo
    hi = a.standoff + a.band if a.band_hi is None else a.band_hi
    print(f"follow at {a.standoff:g} m: in band = {lo:g}-{hi:g} m, never nearer than {a.min_dist:g} m")
    print("run | result | s | flown m | in band after s | dist m 50 held/min/max | in band | est err m | est share | worst | switch | gaps <3 s")
    passed = 0
    for p in a.csv:
        v = score_run(p, a.target, 0.25, 0.4, a.min_s)
        f = follow_metrics(p, a.target, a.settle, lo, hi)
        if "dur" not in v or f is None:
            print(f"{os.path.basename(p)} | {v.get('why', 'never in Offboard')}")
            continue
        why = [] if v["ok"] else [v["why"]]
        if f["flown"] < a.min_flown:
            why.append(f"flew {f['flown']:.0f} m")
        if f["dmin"] < a.min_dist:
            why.append(f"nearest {f['dmin']:.1f} m")
        if f["inside"] < 0.9:
            why.append(f"in band {100 * f['inside']:.0f}%")
        ok = not why
        passed += ok
        print(f"{os.path.basename(p)} | {', '.join(why) or 'pass'} | {v['dur']:.0f} | {f['flown']:.0f} | {f['arrive']:.0f} | "
              f"{f['d50_held']:.1f}/{f['dmin']:.1f}/{f['dmax']:.1f} | {100 * f['inside']:.0f}% | {f['err']:.2f} | "
              f"{100 * f['est_share']:.0f}% | {v['worst']:.2f} | {v['switches']} | {v['gaps_regained']}/{v['gaps']}")
    print(f"passed {passed} of {len(a.csv)}")


if __name__ == "__main__":
    main()
