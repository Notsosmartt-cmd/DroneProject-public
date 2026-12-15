"""Frame by frame, what the node saw against the truth, around a moment of a saved flight.

    python -I tools/audit/flight_window.py FLIGHT_DIR [FROM_S TO_S]     seconds from the start of the follow (default -2 to 6)
"""
import csv
import glob
import re
import sys

d = sys.argv[1]
a, b = (float(sys.argv[2]), float(sys.argv[3])) if len(sys.argv) > 3 else (-2.0, 6.0)
f = [x for x in glob.glob(d + "/run_*.csv") if re.search(r"\d\.csv$", x)][0]
R = list(csv.DictReader(open(f, newline="")))
t0 = next(float(r["t_s"]) for r in R if r["state"] == "tracking")
print("the follow started at", t0)
for v in csv.DictReader(open(f[:-4] + "_vision.csv", newline="")):
    t = float(v["rx_s"])
    if not a <= t - t0 <= b:
        continue
    w = next((q.split(":") for q in v["truth"].split("|") if q.startswith("target_blue:")), None)
    r = min(R, key=lambda r: abs(float(r["t_s"]) - t))
    x, y = (sorted(map(float, w[2:5:2])), sorted(map(float, w[3:6:2]))) if w else ((0, 0), (0, 0))
    tr = " ".join(":".join(q.split(":")[:7]) for q in v["tracks"].split("|") if q)
    print(f"{t - t0:+6.2f} found {v['n_det']} lock {v['locked_id']:>2} seen {v['locked_seen']} {v['event'][:30]:30s}"
          + (f" wearer x {x[0]:.0f}-{x[1]:.0f} y {y[0]:.0f}-{y[1]:.0f} at {w[8]} m" if w else " no truth")
          + f" | pitch {float(r['pitch_deg']):+.1f} turn {r['yaw_rate_cmd_deg_s']} ahead {r['forward_cmd_m_s']} {r['state']} | {tr[:170]}")
