"""Plot a shirt_node run CSV: horizontal error, yaw-rate command and state over time.

    python3 -P tools/plot_run.py <run.csv> <out.png>      (WSL; matplotlib comes with PX4's setup script)
"""
import csv
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

STATES = ["idle", "tracking", "lost", "holding", "stopped"]

rows = list(csv.DictReader(open(sys.argv[1], newline="")))
t = [float(r["t_s"]) for r in rows]
ex = [float(r["error_x"]) for r in rows]
yaw = [float(r["yaw_rate_cmd_deg_s"]) for r in rows]
st = [STATES.index(r["state"]) for r in rows]
sent = [int(r["sent"]) for r in rows]

fig, (a1, a2, a3) = plt.subplots(3, 1, sharex=True, figsize=(10, 7))
a1.plot(t, ex, label="error_x (target offset, -1 left .. +1 right)")
a1.axhspan(-0.4, 0.4, color="0.9", label="central 40% of the frame")
a1.legend(loc="upper right", fontsize=8)
a2.plot(t, yaw, label="yaw-rate command (deg/s)")
a2.axhline(30, ls="--", c="r", lw=0.8)
a2.axhline(-30, ls="--", c="r", lw=0.8, label="cap")
a2.legend(loc="upper right", fontsize=8)
a3.step(t, st, where="post", label="state")
a3.step(t, sent, where="post", label="setpoint sent (1/0)")
a3.set_yticks(range(len(STATES)), STATES)
a3.legend(loc="upper right", fontsize=8)
a3.set_xlabel("seconds since node start")
fig.suptitle(sys.argv[1].rsplit("/", 1)[-1])
fig.tight_layout()
fig.savefig(sys.argv[2], dpi=100)
print(f"{len(rows)} rows, {t[-1]:.1f} s, {sum(sent)} setpoints sent, mean loop step {(t[-1] - t[0]) / max(1, len(t) - 1) * 1000:.1f} ms")
