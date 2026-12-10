"""Export the viewpoints the drone actually flew, from the node's logs of Gazebo runs, for the stills' camera search
(candidate 5 in docs/DATA_POOLS.md; the test chain's step 5, docs/STAGED_PLAN.md vision track step 13). Tool only: no
generator reads this file yet.

    python3 -I tools/flown_viewpoints.py OUT.json <log folder> [more folders] [--min-flown 20] [--states tracking]

Reads every run_<stamp>.csv (node log) below the folders with its run_<stamp>_vision.csv. One sample per processed frame
the node acted on while tracking, weighted by the time to the next one (at most 0.5 s), so runs at the Pi's frame rate
and at the PC's count by time, not by frame. For each sample, from the simulation's truth for the target (the vision
log's truth column, tools/truth_bridge.py):
  distance_m        the target's true distance (camera depth, as the truth bridge gives it)
  camera_height_m   the camera's height above the target's feet, from where the true feet project in the picture and
                    the lens's tilt (the flight profile's camera; DRONE_CAM=stock for logs flown with PX4's level
                    mono_cam; the drone's few degrees of pitch while following are not taken out). Frames with the
                    feet outside the picture are left out of this one
  facing_deg        0 = the person faces the camera, 180 = back to it (the renders' heading to the camera, folded)
  view              front (< 60), side (60-110), back (> 110), as the replays and gazebo_lock_review.py split it
  motion            the person's speed along the line of sight from the node's own follow fit (target_along_m_s):
                    away (> 0.3 m/s), toward (< -0.3), across (between); empty when the node had no fit
and from the node: its range estimate (range_m), so the file also says how far the follow law thought it was.

A run counts as a follow when the drone moved at least --min-flown metres over the ground while tracking; yaw-only runs
(phase 6) are kept apart under "hover" so they do not dilute the follow geometry.

The output holds, per kind (follow, hover): quantiles, one-dimensional shares, and a joint table distance x camera
height x facing (the three things the renders' camera search draws), as shares of tracking time; plus the sources and
how each run was flown. A renderer could draw cameras in proportion to the joint shares.
"""
import argparse
import csv
import glob
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flight_profile  # noqa: E402

# The camera the logs were flown with: the flight profile's, or PX4's own mono_cam with DRONE_CAM=stock in the
# environment (every log before 2026-12-09 21:00).
CAMERA = flight_profile.camera()
FY, CY, H_IMG = CAMERA["fy"], CAMERA["cy"], CAMERA["height"]
TILT = math.radians(CAMERA["tilt_down_deg"])
DIST_EDGES = [0, 1, 1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 20, 30]
HEIGHT_EDGES = [0, 1, 2, 3, 4, 5, 6, 8, 10, 13, 20]
FACING_EDGES = [0, 30, 60, 90, 110, 150, 181]


def bin_of(v, edges):
    for lo, hi in zip(edges, edges[1:]):
        if lo <= v < hi:
            return f"{lo}-{hi}"
    return f">{edges[-1]}" if v >= edges[-1] else f"<{edges[0]}"


def view_of(f):
    return "front" if f < 60 else ("side" if f < 110 else "back")


def motion_of(v):
    if v is None:
        return ""
    return "away" if v > 0.3 else ("toward" if v < -0.3 else "across")


def target_truth(cell, prefix):
    for item in filter(None, cell.split("|")):
        p = item.split(":")
        if p[0].startswith(prefix) and len(p) > 8:
            try:
                return dict(visible=p[1] == "1", box=tuple(float(v) for v in p[2:6]), facing=float(p[6]),
                            covered=float(p[7]), dist=float(p[8]))
            except ValueError:
                return None
    return None


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def run_samples(node_csv, prefix, states):
    vis_path = node_csv[:-4] + "_vision.csv"
    if not os.path.exists(vis_path):
        return None
    rows = list(csv.DictReader(open(node_csv, newline="")))
    vis = {}
    for r in csv.DictReader(open(vis_path, newline="")):
        try:
            vis[int(r["seq"])] = r
        except (KeyError, ValueError):
            continue
    active = [r for r in rows if r.get("state") in ("tracking", "lost", "holding")]
    if not active:
        return None
    flown, last = 0.0, None
    for r in active:
        n, e = num(r.get("north_m")), num(r.get("east_m"))
        if n is None or e is None:
            continue
        if last is not None:
            flown += math.dist((n, e), last)
        last = (n, e)
    picked, seen = [], set()
    for r in rows:
        if r.get("state") not in states or not r.get("frame_id"):
            continue
        seq = int(float(r["frame_id"]))
        if seq in seen or seq not in vis:
            continue
        seen.add(seq)
        picked.append((float(r["t_s"]), r, vis[seq]))
    samples = []
    for (t, r, v), nxt in zip(picked, picked[1:] + [None]):
        w = min(0.5, max(0.0, nxt[0] - t)) if nxt else 0.0
        if w <= 0:
            continue
        tg = target_truth(v.get("truth", ""), prefix)
        if not tg or not tg["visible"]:
            continue
        x1, y1, x2, y2 = tg["box"]
        # the feet's angle below the lens axis plus the lens's tilt, times the distance along the nose
        height = tg["dist"] * math.tan(math.atan((y2 - CY) / FY) + TILT) if y2 < H_IMG - 2 else None
        samples.append(dict(w=w, dist=tg["dist"], height=height, facing=tg["facing"],
                            along=num(r.get("target_along_m_s")), range_est=num(r.get("range_m"))))
    return dict(flown_m=flown, tracking_s=float(active[-1]["t_s"]) - float(active[0]["t_s"]), samples=samples)


def wq(values, q):
    """Weighted quantile of [(value, weight)]."""
    vals = sorted(values)
    total = sum(w for _v, w in vals)
    if not vals or total <= 0:
        return None
    acc = 0.0
    for v, w in vals:
        acc += w
        if acc >= q * total:
            return round(v, 2)
    return round(vals[-1][0], 2)


def summarise(samples):
    total = sum(s["w"] for s in samples)
    if total <= 0:
        return None

    def shares(key_fn, only=None):
        out = {}
        sub = [s for s in samples if only is None or only(s)]
        t = sum(s["w"] for s in sub) or 1.0
        for s in sub:
            k = key_fn(s)
            out[k] = out.get(k, 0.0) + s["w"]
        return {k: round(v / t, 4) for k, v in sorted(out.items(), key=lambda kv: kv[0])}

    qs = (0.05, 0.25, 0.5, 0.75, 0.95)
    has_h = [s for s in samples if s["height"] is not None]
    joint = {}
    for s in has_h:
        k = (bin_of(s["dist"], DIST_EDGES), bin_of(s["height"], HEIGHT_EDGES), bin_of(s["facing"], FACING_EDGES))
        joint[k] = joint.get(k, 0.0) + s["w"]
    th = sum(joint.values()) or 1.0
    errs = [(abs(s["range_est"] - s["dist"]), s["w"]) for s in samples if s["range_est"] is not None]
    return {
        "tracking_s_with_target_in_view": round(total, 1),
        "quantiles": {
            "distance_m": {f"p{int(q * 100)}": wq([(s["dist"], s["w"]) for s in samples], q) for q in qs},
            "camera_height_m": {f"p{int(q * 100)}": wq([(s["height"], s["w"]) for s in has_h], q) for q in qs},
            "facing_deg": {f"p{int(q * 100)}": wq([(s["facing"], s["w"]) for s in samples], q) for q in qs},
            "node_range_error_m": {f"p{int(q * 100)}": wq(errs, q) for q in qs},
        },
        "share_with_camera_height": round(sum(s["w"] for s in has_h) / total, 3),
        "shares": {
            "distance_m": shares(lambda s: bin_of(s["dist"], DIST_EDGES)),
            "camera_height_m": shares(lambda s: bin_of(s["height"], HEIGHT_EDGES), lambda s: s["height"] is not None),
            "view": shares(lambda s: view_of(s["facing"])),
            "motion": shares(lambda s: motion_of(s["along"]) or "no fit"),
            "view_by_motion": {m: shares(lambda s: view_of(s["facing"]), lambda s, m=m: motion_of(s["along"]) == m)
                               for m in ("away", "toward", "across")},
        },
        "joint_distance_height_facing": [
            {"distance_m": k[0], "camera_height_m": k[1], "facing_deg": k[2], "share": round(v / th, 5)}
            for k, v in sorted(joint.items(), key=lambda kv: -kv[1])],
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("out")
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--target", default="target", help="prefix of the target's name in the truth column")
    ap.add_argument("--min-flown", type=float, default=20.0, help="metres flown for a run to count as a follow")
    ap.add_argument("--states", default="tracking", help="node states sampled, comma-separated")
    a = ap.parse_args()
    states = set(a.states.split(","))
    kinds = {"follow": [], "hover": []}
    runs = []
    for folder in a.folders:
        folder = os.path.expanduser(folder)
        for node_csv in sorted(glob.glob(os.path.join(folder, "**", "run_*.csv"), recursive=True)):
            if node_csv.endswith("_vision.csv"):
                continue
            r = run_samples(node_csv, a.target, states)
            if r is None:
                continue
            kind = "follow" if r["flown_m"] >= a.min_flown else "hover"
            kinds[kind].extend(r["samples"])
            runs.append(dict(run=node_csv, kind=kind, flown_m=round(r["flown_m"], 1), tracking_s=round(r["tracking_s"], 1),
                             samples=len(r["samples"])))
    out = {
        "what": "viewpoints flown in Gazebo closed-loop runs (candidate 5, docs/DATA_POOLS.md); shares of tracking time "
                "with the target in view",
        "made": time.strftime("%Y-%m-%d %H:%M"),
        "script": "tools/flown_viewpoints.py",
        "camera": {"which": CAMERA["which"], "fx_px": round(FY, 2), "image": [CAMERA["width"], H_IMG],
                   "tilt_down_deg": CAMERA["tilt_down_deg"],
                   "note": "camera height from the target's true feet row and the lens's tilt"},
        "bins": {"distance_m": DIST_EDGES, "camera_height_m": HEIGHT_EDGES, "facing_deg": FACING_EDGES},
        "sources": [os.path.expanduser(f) for f in a.folders],
        "runs": runs,
        "kinds": {k: summarise(v) for k, v in kinds.items() if v},
    }
    with open(a.out, "w") as f:
        json.dump(out, f, indent=1)
    for k, s in out["kinds"].items():
        if not s:
            continue
        q = s["quantiles"]
        n = sum(1 for r in runs if r["kind"] == k)
        print(f"{k}: {n} runs, {s['tracking_s_with_target_in_view']:.0f} s with the target in view; distance "
              f"p5/p50/p95 {q['distance_m']['p5']}/{q['distance_m']['p50']}/{q['distance_m']['p95']} m; camera height "
              f"p5/p50/p95 {q['camera_height_m']['p5']}/{q['camera_height_m']['p50']}/{q['camera_height_m']['p95']} m; "
              f"views {s['shares']['view']}; motion {s['shares']['motion']}")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    sys.exit(main())
