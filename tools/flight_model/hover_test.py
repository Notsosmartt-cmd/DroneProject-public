"""Fly one automatic take-off and hover on a build of the simulated drone and measure it (wiki problem S7).

In WSL, through the gazebo lane:
    python3 -I tools/flight_model/hover_test.py OUT NAME --variant qav250_logs [--volts 11.0 | --pack 12.4] [--secs 30]
        [--alt 1.5] [--real-gains] [--set NAME=VALUE ...] [--world shirt_lawn]
--volts: one fixed voltage. --pack: the sagging battery (voltage.py) starting at that many volts. --real-gains: the
Pixhawk's own rate gains in place of the QAV250 set. Writes OUT/NAME/{flight.ulg,result.json,sim.log}; heights and places
are the simulator's true ones.
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUILD = os.environ.get("PX4_DIR", os.path.expanduser("~/PX4-Autopilot")) + "/build/px4_sitl_default"
ROOT = BUILD + "/rootfs"
# the Pixhawk's saved rate gains, 2026-12-13
REAL_GAINS = {"MC_ROLLRATE_P": 0.15, "MC_ROLLRATE_I": 0.2, "MC_ROLLRATE_D": 0.003, "MC_PITCHRATE_P": 0.15, "MC_PITCHRATE_I": 0.2, "MC_PITCHRATE_D": 0.003,
              "MC_YAWRATE_P": 0.2, "MC_YAWRATE_I": 0.1}


def measure(ulg, alt):
    import numpy as np
    from pyulog import ULog
    u = ULog(ulg)
    d = lambda n: next((x.data for x in u.data_list if x.name == n and x.multi_id == 0), None)  # noqa: E731
    arm, g, m = d("actuator_armed"), d("vehicle_local_position_groundtruth"), d("actuator_motors")
    w, att = d("vehicle_angular_velocity"), d("vehicle_attitude")
    t = lambda x: x["timestamp"] / 1e6  # noqa: E731
    a = t(arm)[np.argmax(arm["armed"] > 0)]
    h = -(g["z"] - np.median(g["z"][t(g) < a][-50:]))
    dist = np.hypot(g["x"] - np.interp(a, t(g), g["x"]), g["y"] - np.interp(a, t(g), g["y"]))
    off = t(arm)[-1]
    k = np.where((t(arm) > a) & (arm["armed"] == 0))[0]
    if len(k):
        off = t(arm)[k[0]]
    up = t(g)[np.argmax((t(g) > a) & (h > 0.3))]
    s = (t(g) > up + 12) & (t(g) < off - 1)
    cmd = np.sqrt(np.mean([np.nan_to_num(m[f"control[{i}]"]) ** 2 for i in range(4)], 0))
    sm = (t(m) > up + 12) & (t(m) < off - 1)
    sw = (t(w) > up + 12) & (t(w) < off - 1)
    q = [att[f"q[{i}]"] for i in range(4)]
    tilt = np.degrees(np.arccos(np.clip(1 - 2 * (q[1] ** 2 + q[2] ** 2), -1, 1)))
    pitch = np.degrees(np.arcsin(np.clip(2 * (q[0] * q[2] - q[3] * q[1]), -1, 1)))
    sa = (t(att) > up + 12) & (t(att) < off - 1)
    fly = (t(att) > a) & (t(att) < off - 0.5)
    r = {"climbed": bool(h.max() > 0.5 * alt), "hover_command": round(float(cmd[sm].mean()), 3) if sm.any() else None,
         "height_m": round(float(h[s].mean()), 2) if s.any() else None, "height_min_max": [round(float(h[s].min()), 2), round(float(h[s].max()), 2)] if s.any() else None,
         "highest_m": round(float(h.max()), 2), "farthest_sideways_m": round(float(dist[(t(g) > a) & (t(g) < off)].max()), 2),
         "sideways_in_hover_m": round(float(dist[s].max()), 2) if s.any() else None,
         "wobble_deg_s": [round(float(np.degrees(w[f"xyz[{i}]"][sw].std())), 2) for i in range(3)] if sw.any() else None,
         "pitch_deg": round(float(pitch[sa].mean()), 1) if sa.any() else None, "most_tilt_deg": round(float(tilt[fly].max()), 1)}
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("name")
    ap.add_argument("--variant", default="qav250_logs")
    ap.add_argument("--volts", type=float)
    ap.add_argument("--pack", type=float)
    ap.add_argument("--secs", type=float, default=30)
    ap.add_argument("--alt", type=float, default=1.5)
    ap.add_argument("--real-gains", action="store_true")
    ap.add_argument("--set", action="append", default=[])
    ap.add_argument("--world", default="shirt_lawn")
    ap.add_argument("--baro", default="off")
    ap.add_argument("--real-params", action="store_true")
    ap.add_argument("--no-gps", action="store_true")
    ap.add_argument("--replay", default="", help="sticks file: t,pitch,roll,throttle,yaw (-1..1), flown in Altitude mode")
    ap.add_argument("--trace", default="")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--measure-only", action="store_true")
    a = ap.parse_args()
    out = os.path.join(a.out, a.name)
    if a.measure_only:
        print(json.dumps(measure(out + "/flight.ulg", a.alt)))
        return
    from pymavlink import mavutil
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    px = {"EKF2_GPS_CTRL": 7, "EKF2_EV_CTRL": 0, "SIM_GPS_USED": 10, "MIS_TAKEOFF_ALT": a.alt, "COM_DISARM_PRFLT": 60}
    if a.real_params:
        sys.path.insert(0, REPO + "/tools/one_button")
        from real_params import load
        px = {**load(), "EKF2_EV_CTRL": 0, "SIM_GPS_USED": 10, "MIS_TAKEOFF_ALT": a.alt, "COM_DISARM_PRFLT": 60, "COM_RC_IN_MODE": 1, "NAV_DLL_ACT": 0,
              "RC_MAP_KILL_SW": 0, "RC_MAP_FLTMODE": 0}
    px |= REAL_GAINS if a.real_gains else {}
    if a.no_gps:
        px |= {"SIM_GPS_USED": 0, "COM_ARM_WO_GPS": 1}
    px |= dict(s.split("=") for s in a.set)
    env = dict(os.environ, GZ_PARTITION="px4sim", SIM_PARAMS=" ".join(f"{k}={v}" for k, v in px.items()), BARO_ERROR=a.baro,
               BARO_ARGS=f"--seed {a.seed} --csv {out}/baro.csv" + (f" --trace {a.trace}" if a.trace else ""))
    if a.volts or a.pack:
        env["SIM_VOLTS"] = str(a.volts or a.pack)
    subprocess.run(["bash", REPO + "/sim/gazebo/stop_sim.sh"], capture_output=True)
    saved = {f: open(f, "rb").read() for f in glob.glob(ROOT + "/parameters*.bson")}
    t_start = time.time()
    sim = subprocess.Popen(["bash", REPO + "/sim/gazebo/run_sim.sh", "--world", a.world, "--variant", a.variant, "--headless", "--no-qgc"],
                           stdout=open(out + "/sim.log", "w"), stderr=subprocess.STDOUT, env=env, start_new_session=True)
    pack, res = None, {"name": a.name, "variant": a.variant, "volts": a.volts, "pack": a.pack, "baro": a.baro, "seed": a.seed, "params": px}
    try:
        for _ in range(100):
            s = open(out + "/sim.log", errors="replace").read()
            if "Startup script returned successfully" in s and ("home set" in s or a.no_gps):
                break
            time.sleep(1)
        else:
            raise RuntimeError("PX4 not ready")
        if a.pack:
            pack = subprocess.Popen([sys.executable, "-I", REPO + "/tools/flight_model/voltage.py", "--variant", a.variant, "--start", str(a.pack), "--csv", out + "/pack.csv"],
                                    env=dict(env, PX4_PARAM_BIN=BUILD + "/bin/px4-param"))
        m = mavutil.mavlink_connection("udpout:127.0.0.1:18570", source_system=255, source_component=190)
        t0 = last = time.time()
        sticks = [[float(v) for v in l.split(",")] for l in open(a.replay).read().splitlines()[1:]] if a.replay else []
        sim_now, sim_arm, sent = None, None, 0.0
        if a.no_gps:
            time.sleep(12)
            t0 = time.time()
        asked = 0
        armed = None
        while time.time() - t0 < 120:
            if time.time() - last > 0.5:
                m.mav.heartbeat_send(6, 8, 0, 0, 4)
                last = time.time()
            msg = m.recv_match(blocking=True, timeout=0.05)
            if msg and msg.get_type() == "HEARTBEAT" and msg.get_srcComponent() == 1 and msg.base_mode & 128 and armed is None:
                armed = time.time()
            if msg and msg.get_type() == "ATTITUDE":
                sim_now = msg.time_boot_ms / 1000
                if armed and sim_arm is None:
                    sim_arm = sim_now
            if sticks and time.time() - sent > 0.02:
                sent = time.time()
                s = (0, 0, 0, -1, 0)
                if sim_arm is not None:
                    past = [x for x in sticks if x[0] <= sim_now - sim_arm]
                    s = past[-1] if past else s
                    if sim_now - sim_arm > sticks[-1][0] or sim_now - sim_arm > 32.6:
                        break
                m.mav.manual_control_send(1, round(s[1] * 1000), round(s[2] * 1000), round((s[3] + 1) * 500), round(s[4] * 1000), 0)
            if sticks and armed is None and time.time() - t0 > 8 and time.time() - asked > 3:
                m.mav.command_long_send(1, 1, 176, 0, 1, 2, 0, 0, 0, 0, 0)               # Altitude mode
                m.mav.command_long_send(1, 1, 400, 0, 1, 0, 0, 0, 0, 0, 0)
                asked = time.time()
            if not sticks and armed is None and time.time() - t0 > 8 and time.time() - asked > 3:
                n = float("nan")
                m.mav.command_long_send(1, 1, 22, 0, 0, 0, 0, n, n, n, n)        # take off to MIS_TAKEOFF_ALT, then arm
                m.mav.command_long_send(1, 1, 400, 0, 1, 0, 0, 0, 0, 0, 0)
                asked = time.time()
            if armed and time.time() - armed > a.secs + 14:
                break
        res["armed"] = armed is not None
        m.mav.command_long_send(1, 1, 400, 0, 0, 21196, 0, 0, 0, 0, 0)
        time.sleep(2)
    except Exception as e:  # noqa: BLE001
        res["error"] = str(e)
    finally:
        if pack:
            pack.terminate()
        subprocess.run(["bash", REPO + "/sim/gazebo/stop_sim.sh"], capture_output=True)
        try:
            sim.wait(10)
        except subprocess.TimeoutExpired:
            sim.kill()
        for f, b in saved.items():
            open(f, "wb").write(b)
    logs = [f for f in glob.glob(ROOT + "/log/**/*.ulg", recursive=True) if os.path.getmtime(f) > t_start]
    if logs:
        shutil.copy(max(logs, key=os.path.getmtime), out + "/flight.ulg")
        try:
            res.update(measure(out + "/flight.ulg", a.alt))
        except Exception as e:  # noqa: BLE001
            res["measure_error"] = repr(e)
    json.dump(res, open(out + "/result.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "params"}))


if __name__ == "__main__":
    main()
