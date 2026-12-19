"""How wrong the node's distance is, and how fast that changes: in Gazebo's flights and in the fast simulator's, side by side (S36).
   python3 -P range_error.py gazebo ROWS_DIR SETS_DIR SET ...     (needs the flights' run_*.csv)
   python3 -P range_error.py fast TRACE_DIR"""
import csv
import glob
import os
import sys

import numpy as np


def show(name, E):
    """E: (t, node's distance less the true one, true distance) of each flight"""
    P, S, D = [], [], []
    for t, e, d in E:
        u = np.arange(t[0], t[-1], 0.1)
        x, k = np.interp(u, t, e), np.interp(u, t, d)
        ok = (k > 1.5) & (k < 4)
        P += list(x[ok])
        S += list((x[5:] - x[:-5])[ok[5:]])
        D += list(np.abs(np.gradient(k, 0.1))[ok])
    q = lambda v: " ".join(f"{a:+.2f}" for a in np.percentile(v, [5, 25, 50, 75, 95]))  # noqa: E731
    print(f"{name}: {len(E)} flights; error (5 25 50 75 95%) {q(P)} m; change of it in 0.5 s {q(S)} m; speed along the view, typical {np.median(D):.2f} m/s, 90% under {np.percentile(D, 90):.2f}")


E = []
if sys.argv[1] == "fast":
    for f in sorted(glob.glob(sys.argv[2] + "/*_node.csv")):
        T = np.genfromtxt(f[:-9] + ".csv", delimiter=",", names=True)
        N = [r for r in csv.DictReader(open(f)) if r["range_m"] and r["state"] == "tracking"]
        t = np.array([float(r["capture_s"]) for r in N])
        d = np.interp(t, T["t"], T["distance"])
        E.append((t, np.array([float(r["range_m"]) for r in N]) - d, d))
    show("fast", [x for x in E if len(x[0]) > 100])
else:
    for s in sys.argv[4:]:
        E = []
        for f in sorted(glob.glob(f"{sys.argv[3]}/{s}/*/run_*.csv")):
            if f.endswith("_vision.csv"):
                continue
            z = np.load(f"{sys.argv[2]}/{s}_{os.path.basename(os.path.dirname(f))}.npz")
            p = z["pic"][z["pic"][:, 1] == 0]
            N = [r for r in csv.DictReader(open(f)) if r["range_m"] and r["state"] == "tracking"]
            t = np.array([float(r["capture_s"]) for r in N]) + float(z["start"])
            d = np.interp(t, p[:, 0], np.hypot(p[:, 8] - p[:, 2], p[:, 9] - p[:, 3]))
            E.append((t, np.array([float(r["range_m"]) for r in N]) - d, d))
        show("gazebo " + s, E)
