"""Plot height, height setpoint, vertical speed and flight mode from a PX4 .ulg log.

Runs in WSL with the system python3 (pyulog and matplotlib come with PX4's setup script):
    python3 -I tools/ulog_plot.py <log.ulg> <out.png>
PX4 reports z downward, so height = -z.
"""
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pyulog import ULog

NAV_STATES = {0: "Manual", 1: "Altitude", 2: "Position", 3: "Mission", 4: "Hold", 5: "Return",
              14: "Offboard", 17: "Takeoff", 18: "Land"}

log_path, out = sys.argv[1], sys.argv[2]
ulog = ULog(log_path, ["vehicle_local_position", "vehicle_local_position_setpoint", "vehicle_status"])
t0, t_end = ulog.start_timestamp, ulog.last_timestamp
data = {}
for d in ulog.data_list:
    if d.multi_id != 0:
        continue
    keep = (d.data["timestamp"] >= t0) & (d.data["timestamp"] <= t_end)  # drop stray samples with bad timestamps
    data[d.name] = {k: v[keep] for k, v in d.data.items()}

lp = data["vehicle_local_position"]
t = (lp["timestamp"] - t0) / 1e6
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, sharex=True, figsize=(10, 7))
ax1.plot(t, -lp["z"], label="height (m)")
if "vehicle_local_position_setpoint" in data:
    sp = data["vehicle_local_position_setpoint"]
    ax1.plot((sp["timestamp"] - t0) / 1e6, -sp["z"], "--", label="height setpoint (m)")
ax1.set_ylabel("m")
ax1.legend(loc="upper right")
ax2.plot(t, -lp["vz"], label="climb rate (m/s)")
ax2.set_ylabel("m/s")
ax2.legend(loc="upper right")
st = data["vehicle_status"]
ts = (st["timestamp"] - t0) / 1e6
ax3.step(ts, st["nav_state"], where="post", label="nav_state")
ax3.step(ts, st["arming_state"], where="post", label="arming_state (2 = armed)")
used = sorted(set(int(v) for v in st["nav_state"]))
ax3.set_yticks(sorted(set(used + [1, 2])))
ax3.set_ylabel("state")
ax3.set_xlabel("seconds since log start")
ax3.legend(loc="upper right")
ax3.set_title("modes seen: " + ", ".join(NAV_STATES.get(v, str(v)) for v in used), fontsize=9)
armed_t = ts[st["arming_state"] == 2]
if len(armed_t):  # show the armed period with 10 s either side; the log itself can start long before
    ax3.set_xlim(max(0, armed_t.min() - 10), min(t[-1], armed_t.max() + 10))
fig.suptitle(log_path.rsplit("/", 1)[-1])
fig.tight_layout()
fig.savefig(out, dpi=100)

print(f"duration {t[-1]:.0f} s, max height {(-lp['z']).max():.2f} m, modes {used}")
