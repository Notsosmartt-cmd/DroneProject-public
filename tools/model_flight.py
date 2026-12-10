"""Hover and square flight for checking a simulated vehicle model, scored from PX4's own log (SIM_PLAN phase 10 step 4).

Runs in WSL against a running simulation (started by tools/model_flight.sh), with the system python3 and the user
site-packages (pymavlink, pyulog), so without -I:
    python3 tools/model_flight.py --world scene_grass_trees --drone qav250_0 [--alt 5] [--hover 30] [--side 5]

Acts as the ground station on PX4's offboard MAVLink port (UDP 14540; sends GCS heartbeats, so NAV_DLL_ACT is left
alone), arms, takes off to --alt metres, hovers --hover seconds (the real-time factor and camera rate are measured
with tools/gz_rate.py during the hover), flies a square of --side metres (north, east, south, west) with
MAV_CMD_DO_REPOSITION, lands, waits for the disarm, then reads the newest .ulg and prints:
- hover throttle: PX4's hover thrust estimate (hover_thrust_estimate) at the end of the hover, the mean collective
  thrust setpoint and the mean motor command over the hover;
- position hold over the hover: spread (standard deviation) and largest distance from the mean position, per axis;
- attitude steadiness: roll and pitch spread, body rate rms;
- the square: largest tilt and speed, and how close each corner was reached.
"""
import argparse
import glob
import math
import os
import subprocess
import sys
import threading
import time

from pymavlink import mavutil

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_ROOT = os.path.expanduser(os.environ.get("PX4_DIR", "~/PX4-Autopilot")) + "/build/px4_sitl_default/rootfs/log"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--world", required=True)
    ap.add_argument("--drone", default="x500_mono_cam_0")
    ap.add_argument("--alt", type=float, default=5.0)
    ap.add_argument("--hover", type=float, default=30.0)
    ap.add_argument("--side", type=float, default=5.0)
    a = ap.parse_args()

    m = mavutil.mavlink_connection("udpin:0.0.0.0:14540", source_system=255, source_component=190)
    m.wait_heartbeat(timeout=30)
    stop = threading.Event()

    def beat():
        while not stop.is_set():
            m.mav.heartbeat_send(mavutil.mavlink.MAV_TYPE_GCS, mavutil.mavlink.MAV_AUTOPILOT_INVALID, 0, 0, 0)
            time.sleep(1.0)

    threading.Thread(target=beat, daemon=True).start()
    state = {}

    def pump(seconds):
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            msg = m.recv_match(blocking=True, timeout=0.1)
            if msg is None:
                continue
            t = msg.get_type()
            if t == "GLOBAL_POSITION_INT":
                state["gpos"] = msg
            elif t == "LOCAL_POSITION_NED":
                state["lpos"] = msg
            elif t == "HEARTBEAT" and msg.get_srcSystem() == m.target_system and msg.get_srcComponent() == 1:
                state["armed"] = bool(msg.base_mode & mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED)

    def cmd(command, *p, int_frame=None):
        p = list(p) + [0] * (7 - len(p))
        if int_frame is None:
            m.mav.command_long_send(m.target_system, m.target_component, command, 0, *p)
        else:
            m.mav.command_int_send(m.target_system, m.target_component, int_frame, command, 0, 0,
                                   p[0], p[1], p[2], p[3], int(p[4]), int(p[5]), p[6])

    pump(3)
    if "gpos" not in state:
        sys.exit("no position from PX4")
    ground_amsl = state["gpos"].alt / 1000.0
    print(f"connected; ground {ground_amsl:.2f} m AMSL", flush=True)

    for _ in range(10):
        cmd(mavutil.mavlink.MAV_CMD_COMPONENT_ARM_DISARM, 1)
        pump(1)
        if state.get("armed"):
            break
    if not state.get("armed"):
        sys.exit("PX4 refused to arm")
    cmd(mavutil.mavlink.MAV_CMD_NAV_TAKEOFF, 0, 0, 0, float("nan"), float("nan"), float("nan"), ground_amsl + a.alt)
    t_takeoff = time.monotonic()
    while time.monotonic() - t_takeoff < 60:
        pump(0.5)
        if state["gpos"].relative_alt / 1000.0 > a.alt - 0.2:
            break
    pump(5)                                     # let the climb settle before the hover window
    h0 = state["lpos"].time_boot_ms
    print(f"hover at {state['gpos'].relative_alt / 1000.0:.2f} m; hovering {a.hover:.0f} s", flush=True)
    rate = subprocess.Popen(["python3", "-I", f"{REPO}/tools/gz_rate.py", a.world, str(min(20.0, a.hover - 5)), a.drone],
                            stdout=subprocess.PIPE, text=True)
    pump(a.hover)
    h1 = state["lpos"].time_boot_ms
    print(rate.communicate(timeout=30)[0].strip(), flush=True)

    # square: corners in metres north and east of the hover point
    lat0, lon0 = state["gpos"].lat / 1e7, state["gpos"].lon / 1e7
    n0, e0 = state["lpos"].x, state["lpos"].y
    corners = [(a.side, 0.0), (a.side, a.side), (0.0, a.side), (0.0, 0.0)]
    s0 = state["lpos"].time_boot_ms
    misses = []
    for dn, de in corners:
        lat = lat0 + dn / 6378137.0 * 180.0 / math.pi
        lon = lon0 + de / (6378137.0 * math.cos(math.radians(lat0))) * 180.0 / math.pi
        cmd(mavutil.mavlink.MAV_CMD_DO_REPOSITION, -1, 1, 0, float("nan"), lat * 1e7, lon * 1e7, ground_amsl + a.alt,
            int_frame=mavutil.mavlink.MAV_FRAME_GLOBAL)
        best, t_leg, settled = 1e9, time.monotonic(), 0
        while time.monotonic() - t_leg < 40:
            pump(0.2)
            lp = state["lpos"]
            d = math.hypot(lp.x - (n0 + dn), lp.y - (e0 + de))
            best = min(best, d)
            settled = settled + 1 if d < 0.3 and math.hypot(lp.vx, lp.vy) < 0.2 else 0
            if settled >= 5:
                break
        misses.append(best)
        print(f"corner ({dn:.0f} N, {de:.0f} E): nearest {best:.2f} m after {time.monotonic() - t_leg:.1f} s", flush=True)
    s1 = state["lpos"].time_boot_ms

    cmd(mavutil.mavlink.MAV_CMD_NAV_LAND, 0, 0, 0, float("nan"), float("nan"), float("nan"), 0)
    t_land = time.monotonic()
    while time.monotonic() - t_land < 90 and state.get("armed", True):
        pump(0.5)
    print(f"landed and disarmed: {'yes' if not state.get('armed', True) else 'no'}", flush=True)
    stop.set()
    time.sleep(3)
    score_log(h0, h1, s0, s1)


def score_log(h0, h1, s0, s1):
    from pyulog import ULog
    import numpy as np

    logs = sorted(glob.glob(f"{LOG_ROOT}/*/*.ulg"), key=os.path.getmtime)
    if not logs:
        print("no .ulg found")
        return
    path = logs[-1]
    u = ULog(path)
    data = {d.name + (f"_{d.multi_id}" if d.multi_id else ""): d.data for d in u.data_list}

    def window(topic, t0_ms, t1_ms):
        d = data[topic]
        k = (d["timestamp"] >= t0_ms * 1000) & (d["timestamp"] <= t1_ms * 1000)
        return {key: v[k] for key, v in d.items()}

    print(f"log {path}")
    hv = window("hover_thrust_estimate", h0, h1)
    if len(hv["timestamp"]):
        print(f"hover thrust estimate (PX4): end of hover {hv['hover_thrust'][-1]:.3f}, "
              f"mean {hv['hover_thrust'].mean():.3f}, valid {int(hv['valid'][-1])}")
    th = window("vehicle_thrust_setpoint", h0, h1)
    print(f"collective thrust setpoint over the hover: mean {-th['xyz[2]'].mean():.3f}, sd {th['xyz[2]'].std():.3f}")
    mo = window("actuator_motors", h0, h1)
    cmds = [mo[f"control[{i}]"] for i in range(4)]
    print("motor commands over the hover (0-1): " + ", ".join(f"{c.mean():.3f}" for c in cmds))
    lp = window("vehicle_local_position", h0, h1)
    for ax in "xyz":
        v = lp[ax]
        print(f"position hold {ax}: sd {v.std():.3f} m, largest from mean {np.abs(v - v.mean()).max():.3f} m")
    at = window("vehicle_attitude", h0, h1)
    q0, q1, q2, q3 = (at[f"q[{i}]"] for i in range(4))
    roll = np.degrees(np.arctan2(2 * (q0 * q1 + q2 * q3), 1 - 2 * (q1 * q1 + q2 * q2)))
    pitch = np.degrees(np.arcsin(np.clip(2 * (q0 * q2 - q3 * q1), -1, 1)))
    print(f"attitude over the hover: roll sd {roll.std():.2f} deg, pitch sd {pitch.std():.2f} deg")
    av = window("vehicle_angular_velocity", h0, h1)
    rms = [math.degrees(math.sqrt((av[f"xyz[{i}]"] ** 2).mean())) for i in range(3)]
    print(f"body rate rms over the hover: roll {rms[0]:.2f}, pitch {rms[1]:.2f}, yaw {rms[2]:.2f} deg/s")
    sq = window("vehicle_attitude", s0, s1)
    q0, q1, q2, q3 = (sq[f"q[{i}]"] for i in range(4))
    tilt = np.degrees(np.arccos(np.clip(1 - 2 * (q1 * q1 + q2 * q2), -1, 1)))
    sl = window("vehicle_local_position", s0, s1)
    print(f"square: largest tilt {tilt.max():.1f} deg, largest speed {np.hypot(sl['vx'], sl['vy']).max():.2f} m/s, "
          f"height range {(-sl['z']).min():.2f}-{(-sl['z']).max():.2f} m (local frame)")
    sm = window("actuator_motors", s0, s1)
    top = max(sm[f"control[{i}]"].max() for i in range(4))
    print(f"square: highest motor command {top:.3f}")


if __name__ == "__main__":
    main()
