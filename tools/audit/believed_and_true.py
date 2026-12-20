"""What the program believed against the simulator's truth, set by set (problem D20's simulated flights).
    in WSL:  python3 -P tools/audit/believed_and_true.py SET [SET ...]        from 15 s after the hand-over to the end of the follow
Believed: the run log's height from the picture (cam_height_pic_m), the height it holds by (alt_seen_m) and the distance it follows by
(follow_range_m). True: PX4's ground truth and the walker's path. The clocks are joined by the pictures' stamps, which are the simulator's. Then the answers on the wearer."""
import csv
import glob
import json
import os
import sys

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "2")
import numpy as np
from pyulog import ULog

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, REPO + "/tools/one_button")
from takeoff_case import where  # noqa: E402

F = lambda v: float(v) if v not in ("", "nan", None) else np.nan  # noqa: E731


def one(d):
    res = json.load(open(d + "/result.json"))
    h = (res.get("score") or {}).get("handover") or {}
    u = ULog(d + "/flight.ulg", ["vehicle_local_position_groundtruth", "vehicle_status"])
    g, s = (u.get_dataset(n).data for n in ("vehicle_local_position_groundtruth", "vehicle_status"))
    tg, ts = g["timestamp"] / 1e6, s["timestamp"] / 1e6
    off = np.where(s["nav_state"] == 14)[0]
    a = ts[off[0]]
    land = np.where((s["nav_state"] == 18) & (ts > a))[0]
    b = min(ts[off[-1]], ts[land[0]]) if len(land) else ts[off[-1]]
    run = max((f for f in glob.glob(d + "/run_*.csv") if not f.endswith("_vision.csv")), key=os.path.getsize)
    R = [[F(r.get(k)) for k in ("t_s", "north_m", "east_m", "cam_height_pic_m", "alt_seen_m", "follow_range_m")] for r in csv.DictReader(open(run))]
    R = np.array(R)
    n, e = g["x"] - g["x"][0], g["y"] - g["y"][0]
    v = max(glob.glob(d + "/run_*_vision.csv"), key=os.path.getsize)
    V = [r for r in csv.DictReader(open(v)) if r["stamp_s"] and r["rx_s"] and r["tracks"] is not None]      # the last line may be cut short
    rx, st = np.array([[F(r["rx_s"]), F(r["stamp_s"])] for r in V]).T       # a picture's stamp is the simulator's clock, and PX4's
    clock = lambda t: np.interp(t, rx, st)  # noqa: E731
    T = clock(R[:, 0])
    T[(R[:, 0] < rx[0]) | (R[:, 0] > rx[-1])] = np.nan
    m = np.isfinite(T) & np.isfinite(R[:, 1]) & (T > a + 5) & (T < b)
    x, y = np.interp(T[m], tg, n), np.interp(T[m], tg, e)
    miss = float(np.hypot(R[m, 1] - x - np.median(R[m, 1] - x), R[m, 2] - y - np.median(R[m, 2] - y)).mean())
    k = (T > a + 15) & (T < b)
    up = np.interp(T[k], tg, np.median(g["z"][:50]) - g["z"])
    px, py = where(res["case"]["person"], tg)
    gap = np.interp(T[k], tg, np.hypot(n - px, e - py))
    ans = []
    for r in V:
        if not a + 2 < float(r["stamp_s"]) < b:
            continue
        for tr in filter(None, r["tracks"].split("|")):
            f = tr.split(":")
            if f[0] == r["locked_id"] and f[5] == "1" and f[7] != "":
                ans.append(int(np.argmax([float(x) for x in f[7:10]])))
    return h, miss, R[k, 3] - up, R[k, 4] - up, R[k, 5] - gap, up, gap, np.array(ans)


for name in sys.argv[1:]:
    G = [(os.path.basename(d.rstrip("/\\")), one(d.rstrip("/\\"))) for d in sorted(glob.glob(f"{REPO}/sim/flights/takeoff/{name}/*/")) if os.path.exists(d + "/flight.ulg")]
    print(f"\n{name}: {sum(bool(x[0].get('ok')) for _, x in G)} good of {len(G)}; the drone's place by both logs agrees within {max(x[1] for _, x in G):.2f} m")
    f = lambda i: np.concatenate([x[i][np.isfinite(x[i])] for _, x in G])  # noqa: E731
    for i, what in ((2, "height from the picture, off by"), (3, "height it holds by, off by"), (4, "distance it follows by, off by"), (5, "true height"), (6, "true distance")):
        w = f(i)
        each = [np.median(x[i][np.isfinite(x[i])]) for _, x in G if np.isfinite(x[i]).any()]
        print(f"  {what:32s} middle {np.median(w):+.2f} m, 90% from {np.percentile(w, 5):+.2f} to {np.percentile(w, 95):+.2f}; middle of each flight {min(each):+.2f} to {max(each):+.2f}")
    w = np.concatenate([x[7] for _, x in G])
    print(f"  shirt answers on the followed person ({len(w)}): target {100 * (w == 0).mean():.1f}%, not target {100 * (w == 1).mean():.1f}%, can't tell {100 * (w == 2).mean():.1f}%")
    bad = [(k, {a: x[0].get(a) for a in ('height_m', 'distance_m', 'nearest_m', 'too_near_s', 'too_far_s', 'still_following')}) for k, x in G if not x[0].get("ok")]
    print("  each flight, middle: " + "; ".join(f"{k} picture {np.nanmedian(x[2]):+.2f}, held {np.nanmedian(x[3]):+.2f}, distance {np.nanmedian(x[4]):+.2f}" for k, x in G))
    for k, x in bad:
        print("  NOT GOOD", k, x)
