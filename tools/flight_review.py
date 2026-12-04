"""Review hand-flown simulation flights from PX4 .ulg logs: one summary and one picture per flight.

Runs in WSL with the system python3 (pyulog, numpy and matplotlib come with PX4's setup script):
    python3 -P tools/flight_review.py                      # every log from the last 24 hours
    python3 -P tools/flight_review.py <log.ulg> [...]      # chosen logs
    python3 -P tools/flight_review.py --since 2026-12-04   # logs in that UTC date folder and later
Output goes to sim/flights/ (not in git): <log>_flightN.png per flight, and a summary printed and appended
to sim/flights/flights.md. A "flight" is one armed period; PX4 writes one log per armed period, and a log
holds the time from boot (or the last disarm) to disarm, so waiting time is cut off here.
PX4 reports position in metres north/east/down from where it started, so height = -z.
"""
import glob
import math
import os
import sys
import time
from datetime import datetime, timedelta, timezone

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pyulog import ULog

LOG_ROOT = os.path.expanduser("~/PX4-Autopilot/build/px4_sitl_default/rootfs/log")
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sim", "flights")
NAV = {0: "Manual", 1: "Altitude", 2: "Position", 3: "Mission", 4: "Hold", 5: "Return", 6: "Position slow",
       10: "Acro", 12: "Descend", 13: "Termination", 14: "Offboard", 15: "Stabilized", 17: "Takeoff", 18: "Land"}
COLOURS = {2: "tab:blue", 1: "tab:orange", 4: "tab:green", 17: "tab:purple", 18: "tab:red", 5: "tab:brown",
           14: "tab:pink", 0: "tab:gray"}
TOPICS = ["vehicle_status", "vehicle_local_position", "manual_control_setpoint", "vehicle_land_detected",
          "vehicle_attitude", "battery_status", "failsafe_flags"]


def load(path):
    ulog = ULog(path, TOPICS)
    t0, t_end = ulog.start_timestamp, ulog.last_timestamp
    data = {}
    for d in ulog.data_list:
        if d.multi_id != 0:
            continue
        keep = (d.data["timestamp"] >= t0) & (d.data["timestamp"] <= t_end)  # drop stray samples
        data[d.name] = {k: v[keep] for k, v in d.data.items()}
    return ulog, data


def step_at(ts, values, t):
    """Value of a step signal (sampled at ts) at times t."""
    idx = np.searchsorted(ts, t, side="right") - 1
    return values[np.clip(idx, 0, len(values) - 1)]


def armed_periods(st):
    ts, armed = st["timestamp"], st["arming_state"] == 2
    periods, start = [], None
    for t, a in zip(ts, armed):
        if a and start is None:
            start = t
        elif not a and start is not None:
            periods.append((start, t))
            start = None
    if start is not None:
        periods.append((start, ts[-1]))
    return periods


def tilt_deg(q):
    # angle between body z and vertical, from quaternion (w, x, y, z)
    w, x, y, z = q
    c = 1 - 2 * (x * x + y * y)
    return np.degrees(np.arccos(np.clip(c, -1, 1)))


def review(path):
    ulog, data = load(path)
    name = os.path.basename(path)
    try:  # file name is the UTC start time of the log, folder is the UTC date
        utc = datetime.strptime(os.path.basename(os.path.dirname(path)) + " " + name[:8], "%Y-%m-%d %H_%M_%S")
        local_start = utc.replace(tzinfo=timezone.utc).astimezone()
    except ValueError:
        local_start = None
    st, lp = data["vehicle_status"], data["vehicle_local_position"]
    mc = data.get("manual_control_setpoint")
    ld = data.get("vehicle_land_detected")
    att = data.get("vehicle_attitude")
    bat = data.get("battery_status")
    t0 = ulog.start_timestamp
    reports = []
    for n, (a, b) in enumerate(armed_periods(st), 1):
        sel = (lp["timestamp"] >= a) & (lp["timestamp"] <= b)
        if sel.sum() < 2:
            continue
        t = lp["timestamp"][sel]
        x, y, h = lp["x"][sel], lp["y"][sel], -lp["z"][sel]
        vx, vy, vz = lp["vx"][sel], lp["vy"][sel], -lp["vz"][sel]
        hs = np.hypot(vx, vy)
        x0, y0, h0 = x[0], y[0], h[0]
        dist = np.hypot(x - x0, y - y0)
        nav = step_at(st["timestamp"], st["nav_state"], t)
        dt = np.diff(t, append=t[-1]) / 1e6
        landed = step_at(ld["timestamp"], ld["landed"], t).astype(bool) if ld is not None else h - h0 < 0.2
        air = ~landed
        air_s = float(dt[air].sum())
        modes = {}
        for m in np.unique(nav):
            modes[NAV.get(int(m), str(int(m)))] = float(dt[nav == m].sum())
        # mode sequence, merging repeats
        seq = [int(nav[0])] + [int(v) for i, v in enumerate(nav[1:], 1) if v != nav[i - 1]]
        lines = [f"### {name} flight {n}" + (f" (started {(local_start + timedelta(seconds=(a - t0) / 1e6)):%Y-%m-%d %H:%M:%S} local)" if local_start else ""),
                 f"- Armed {(b - a) / 1e6:.0f} s, in the air {air_s:.0f} s; "
                 f"modes in order: {' > '.join(NAV.get(m, str(m)) for m in seq)}",
                 "- Time per mode: " + ", ".join(f"{k} {v:.0f} s" for k, v in sorted(modes.items(), key=lambda kv: -kv[1])),
                 f"- Highest {h.max() - h0:.1f} m above the takeoff point; farthest {dist.max():.1f} m away; "
                 f"fastest {hs.max():.1f} m/s across the ground, climb {vz.max():.1f} m/s, descent {-vz.min():.1f} m/s"]
        if att is not None:
            asel = (att["timestamp"] >= a) & (att["timestamp"] <= b)
            q = [att[f"q[{i}]"][asel] for i in range(4)]
            if len(q[0]):
                lines.append(f"- Steepest tilt {tilt_deg(q).max():.0f} degrees")
        if mc is not None:
            msel = (mc["timestamp"] >= a) & (mc["timestamp"] <= b)
            if msel.any():
                sticks = np.vstack([mc[k][msel] for k in ("roll", "pitch", "yaw")])
                moving = (np.abs(sticks) > 0.1).any(axis=0)
                lines.append(f"- Right stick or yaw off centre {100 * moving.mean():.0f}% of the armed time; "
                             f"throttle stick from {mc['throttle'][msel].min():+.2f} to {mc['throttle'][msel].max():+.2f} "
                             "(-1 bottom, 0 middle, +1 top)")
        # landing: descent rate in the last second before touching down
        touch = np.where(air[:-1] & ~air[1:])[0]
        if len(touch):
            i = touch[-1]
            win = (t >= t[i] - 2e6) & (t <= t[i])  # land detection lags touchdown, so look back 2 s
            lines.append(f"- Last touchdown: fastest descent in the 2 s before it {max(0.0, -vz[win].min()):.1f} m/s, "
                         f"{dist[i]:.1f} m from the takeoff point")
        end_mode = NAV.get(int(nav[-1]), str(int(nav[-1])))
        if time.time() - os.path.getmtime(path) < 30 and st["arming_state"][-1] == 2:
            lines.append(f"- Still armed when read: the log is being written (now in {end_mode}); review it again after landing")
        else:
            lines.append(f"- Ended: disarmed in {end_mode}" + (" on the ground" if not air[-1] else " IN THE AIR"))
        fs = (st["timestamp"] >= a) & (st["timestamp"] <= b) & st["failsafe"].astype(bool)
        if fs.any():
            first = (st["timestamp"][fs][0] - a) / 1e6
            causes = []
            ff = data.get("failsafe_flags")
            if ff is not None:  # flags that were off at arming and came on during the flight
                fsel = (ff["timestamp"] >= a) & (ff["timestamp"] <= b)
                for k, v in ff.items():
                    if k.startswith("timestamp") or k.startswith("mode_req") or v.dtype.kind not in "biu" or not fsel.any():
                        continue
                    vv = v[fsel].astype(bool)
                    if not vv[0] and vv.any():
                        causes.append(k)
            lines.append(f"- **Failsafe** from {first:.0f} s after arming" + (f": {', '.join(causes)}" if causes else ""))
        if bat is not None:
            bsel = (bat["timestamp"] >= a) & (bat["timestamp"] <= b)
            if bsel.any():
                lines.append(f"- Simulated battery {100 * bat['remaining'][bsel][0]:.0f}% to {100 * bat['remaining'][bsel][-1]:.0f}% "
                             "(the simulator drains it in about a minute and stops at 50%; not a real battery estimate)")

        fig = plt.figure(figsize=(12, 7.5))
        ax_map = fig.add_subplot(1, 2, 1)
        for m in np.unique(nav):
            k = nav == m
            ax_map.scatter(y[k] - y0, x[k] - x0, s=2, color=COLOURS.get(int(m), "black"), label=NAV.get(int(m), str(int(m))))
        ax_map.plot(0, 0, "k^", ms=10, label="takeoff")
        ax_map.set_xlabel("east (m)")
        ax_map.set_ylabel("north (m)")
        ax_map.set_aspect("equal", adjustable="datalim")
        ax_map.set_title("Track seen from above, coloured by mode")
        from matplotlib.lines import Line2D
        handles = [Line2D([], [], ls="", marker="o", color=COLOURS.get(int(m), "black"), label=NAV.get(int(m), str(int(m))))
                   for m in np.unique(nav)] + [Line2D([], [], ls="", marker="^", color="k", label="takeoff")]
        ax_map.legend(handles=handles, loc="best", fontsize=8)
        ts = (t - a) / 1e6
        ax_h = fig.add_subplot(3, 2, 2)
        ax_h.plot(ts, h - h0)
        ax_h.set_ylabel("height (m)")
        ax_s = fig.add_subplot(3, 2, 4, sharex=ax_h)
        ax_s.plot(ts, hs, label="ground speed")
        ax_s.plot(ts, vz, label="climb rate")
        ax_s.set_ylabel("m/s")
        ax_s.legend(loc="upper right", fontsize=8)
        ax_k = fig.add_subplot(3, 2, 6, sharex=ax_h)
        if mc is not None and msel.any():
            tm = (mc["timestamp"][msel] - a) / 1e6
            for k in ("throttle", "yaw", "pitch", "roll"):
                ax_k.plot(tm, mc[k][msel], lw=0.8, label=k)
            ax_k.legend(loc="upper right", fontsize=7, ncol=4)
        ax_k.set_ylabel("sticks")
        ax_k.set_xlabel("seconds since arming")
        fig.suptitle(f"{name}, flight {n}")
        fig.tight_layout()
        os.makedirs(OUT_DIR, exist_ok=True)
        png = os.path.join(OUT_DIR, f"{name[:-4]}_flight{n}.png")
        fig.savefig(png, dpi=90)
        plt.close(fig)
        lines.append(f"- Picture: sim/flights/{os.path.basename(png)}")
        reports.append("\n".join(lines))
    return reports


def main(argv):
    if argv and argv[0] == "--since":
        logs = sorted(p for p in glob.glob(os.path.join(LOG_ROOT, "*", "*.ulg"))
                      if os.path.basename(os.path.dirname(p)) >= argv[1])
    elif argv:
        logs = argv
    else:
        cutoff = time.time() - 24 * 3600
        logs = sorted(p for p in glob.glob(os.path.join(LOG_ROOT, "*", "*.ulg")) if os.path.getmtime(p) > cutoff)
    out = []
    for p in logs:
        try:
            out += review(p)
        except Exception as e:  # a log still being written can be cut short
            out.append(f"### {os.path.basename(p)}\n- could not read: {e}")
    text = "\n\n".join(out) if out else "No armed flights found."
    print(text)
    if out:
        os.makedirs(OUT_DIR, exist_ok=True)
        with open(os.path.join(OUT_DIR, "flights.md"), "a") as f:
            f.write(f"\n<!-- reviewed {datetime.now():%Y-%m-%d %H:%M} -->\n" + text + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
