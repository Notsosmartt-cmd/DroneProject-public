"""Audit check (2026-12-08), third part of sim_recheck.py: the longest stretch each run spent without the target
(node side), against the 3.0 s stop.

    python3 -I tools/audit/sim_recheck3.py [LOG_DIR]     (in WSL; LOG_DIR defaults to ~/node_logs)
"""
import csv, os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
LOGS = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/node_logs")
rows = list(csv.DictReader(open(os.path.join(LOGS, "run_20261205_134712.csv"), newline="")))
act = [r for r in rows if r["state"] in ("tracking", "lost", "holding", "stopped")]
t0 = float(act[0]["t_s"])
start = None
for r in act:
    t = float(r["t_s"])
    if r["state"] != "tracking" and start is None:
        start = t
    elif r["state"] == "tracking" and start is not None:
        if t - start > 2.0:
            print(f"node-side unseen stretch {t - start:.2f} s starting t+{start - t0:.1f} s (stop at 3.00)")
        start = None
# every run in the claimed sets: longest node-side unseen stretch
import glob
def longest(path):
    rows = list(csv.DictReader(open(path, newline="")))
    act = [r for r in rows if r["state"] in ("tracking", "lost", "holding", "stopped")]
    best, start = 0.0, None
    for r in act:
        t = float(r["t_s"])
        if r["state"] != "tracking" and start is None:
            start = t
        elif r["state"] == "tracking" and start is not None:
            best = max(best, t - start); start = None
    return best
sys.path.insert(0, HERE)
from sim_recheck import SETS
for name, runs in SETS.items():
    vals = [longest(os.path.join(LOGS, b + ".csv")) for b in runs]
    print(f"{name}: longest node-side unseen stretch per run: " + ", ".join(f"{v:.2f}" for v in vals))
