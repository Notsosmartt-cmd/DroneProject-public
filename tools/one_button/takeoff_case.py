"""One automatic take-off with chosen faults, on the drone fitted to the flight logs (wiki problem S28).

In WSL, through the gazebo lane (tools/one_button/takeoff_set.sh):
    python3 -P tools/one_button/takeoff_case.py OUT CASES.json NAME      flies the case and scores it
    python3 -P tools/one_button/takeoff_case.py OUT CASES.json --score   scores every flown case again

The drone flies the Pixhawk's own saved settings (real_params.py) plus ADDED, and is started by the radio's button alone
(RadioLogic of one_button_test.py): press, PX4's Takeoff, Hold, then the way out. A case is a set of these, all optional:
  volts / pack     one fixed voltage / a sagging battery that starts at this no-load voltage (default: pack 12.0)
  turn             turning response 1.0, 0.6 or 0.3 of the model's (default 0.6)
  baro, seed       the barometer's measured error (baro_error.json), drawn from the seed
  gps_zone         1 open sky, 2 forest edge (the second PX4 build); gps_late: seconds without GPS after the start
  wind, gust       steady wind in m/s from a direction drawn from the seed; gust: the share it swings by
  slope            tilt of the ground under the drone in degrees, its direction drawn from the seed (or slope_dir: nose_up ...)
  alt, set         take-off height (1.5); other settings {NAME: VALUE}
  exit             land (default: SB out of Position and back, throttle down), landmode, hold, radio, gps_hover, gps_climb, kill
"""
import glob
import json
import math
import os
import random
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
HOME = os.path.expanduser("~")
ADDED = {"COM_FLTMODE2": 10, "COM_FLTMODE3": 4, "COM_FLTMODE5": 11, "RC_MAP_ARM_SW": 7, "RC_MAP_OFFB_SW": 8, "RC_CHAN_CNT": 8}
VARIANT = {1.0: "qav250_logs", 0.6: "qav250_logs_turn06", 0.3: "qav250_logs_turn03"}
MARKS = {"height_off_m": 0.3, "sideways_m": 1.0, "tilt_deg": 25.0}
DRAG = 0.063        # wind force per kg and m/s: an estimate (0.015 m2 of drag area at 5 m/s), no log to fit it to


def world_file(c, rnd):
    """The lawn without its walking figures, with the case's wind and tilted ground."""
    import re
    t = open(REPO + "/sim/gazebo/worlds/shirt_lawn.sdf", encoding="utf-8").read()
    t = re.sub(r"<actor .*?</actor>", "", t, flags=re.S)
    name, pose, extra = "takeoff_case", None, ""
    t = t.replace('<world name="shirt_lawn">', f'<world name="{name}">')
    if c.get("wind"):
        a = rnd.uniform(0, 2 * math.pi)
        extra += f"<wind><linear_velocity>{c['wind'] * math.cos(a):.3f} {c['wind'] * math.sin(a):.3f} 0</linear_velocity></wind>"
        c["wind_toward_deg"] = round(math.degrees(a))
    if c.get("slope"):
        a = {"nose_up": math.pi, "nose_down": 0.0, "left_down": -math.pi / 2, "right_down": math.pi / 2}.get(c.get("slope_dir"), rnd.uniform(-math.pi, math.pi))
        s = math.radians(c["slope"])
        roll, pitch = s * math.sin(a), s * math.cos(a)          # pitch > 0: nose down
        c["slope_nose_down_deg"], c["slope_right_down_deg"] = round(math.degrees(pitch), 1), round(math.degrees(roll), 1)
        extra += (f'<model name="slope"><static>true</static><pose>0 0 0.2 {roll:.4f} {pitch:.4f} 0</pose><link name="link">'
                  '<collision name="c"><geometry><box><size>4 4 0.02</size></box></geometry></collision>'
                  '<visual name="v"><geometry><box><size>4 4 0.02</size></box></geometry></visual></link></model>')
        pose = f"0,0,0.23,{roll:.4f},{pitch:.4f},0"
    t = t.replace("</world>", extra + "</world>")
    open(f"{REPO}/sim/gazebo/worlds/{name}.sdf", "w", encoding="utf-8").write(t)
    return name, pose


def server_config(c, out, px4):
    """PX4's list of Gazebo systems plus wind, gusts included."""
    t = open(px4 + "/src/modules/simulation/gz_bridge/server.config").read()
    g = c.get("gust", 0.0)
    w = ('<plugin entity_name="*" entity_type="world" filename="gz-sim-wind-effects-system" name="gz::sim::systems::WindEffects">'
         f"<force_approximation_scaling_factor>{DRAG}</force_approximation_scaling_factor><horizontal><magnitude><time_for_rise>1</time_for_rise>"
         f"<sin><amplitude_percent>{g}</amplitude_percent><period>4</period></sin><noise type=\"gaussian\"><mean>0</mean><stddev>{g * 0.1:.4f}</stddev></noise></magnitude>"
         "<direction><time_for_rise>5</time_for_rise><sin><amplitude>5</amplitude><period>20</period></sin></direction></horizontal></plugin>")
    open(out + "/server.config", "w").write(t.replace("</plugins>", w + "</plugins>"))
    return out + "/server.config"


def fly(out, name, c):
    px4 = HOME + ("/PX4-gpsnoise" if c.get("gps_zone") else "/PX4-Autopilot")
    os.environ["PX4_DIR"] = px4
    sys.path.insert(0, HERE)
    import one_button_test as ob
    from ready import Ready
    from real_params import load
    d = f"{out}/{name}"
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    rnd, alt = random.Random(c.get("seed", 1)), c.get("alt", 1.5)
    variant = VARIANT[c.get("turn", 0.6)]
    world, pose = world_file(c, rnd)
    late = c.get("gps_late", 0)
    px = {**load(), **ADDED, "EKF2_EV_CTRL": 0, "MIS_TAKEOFF_ALT": alt, "SIM_GPS_USED": 0 if late else 10, **c.get("set", {})}
    if c.get("gps_zone"):
        px["SIM_GPS_ZONE"] = c["gps_zone"]
    start_volts = c.get("volts") or c.get("pack") or 12.0
    env = dict(os.environ, GZ_PARTITION="px4sim", SIM_PARAMS=" ".join(f"{k}={v}" for k, v in px.items()), SIM_VOLTS=str(start_volts),
               BARO_ERROR="table" if c.get("baro") else "off", BARO_ARGS=f"--seed {c.get('seed', 1)} --csv {d}/baro.csv")
    if pose:
        env["PX4_GZ_MODEL_POSE"] = pose
    if c.get("wind"):
        env["SIM_SERVER_CONFIG"] = server_config(c, d, px4)
    subprocess.run(["bash", REPO + "/sim/gazebo/stop_sim.sh"], capture_output=True)
    # PX4's own saved settings, kept on disk during the flight: a flight that was cut off leaves them for the next one to put back
    keep = ob.ROOT + "/takeoff_case_saved"
    for f in glob.glob(keep + "/*.bson"):
        shutil.copy(f, ob.ROOT)
    saved = {f: open(f, "rb").read() for f in glob.glob(ob.ROOT + "/parameters*.bson")}
    os.makedirs(keep, exist_ok=True)
    for f in saved:
        shutil.copy(f, keep)
    t_start = time.time()
    sim = subprocess.Popen(["bash", REPO + "/sim/gazebo/run_sim.sh", "--world", world, "--variant", variant, "--headless", "--no-qgc"],
                           stdout=open(d + "/sim.log", "w"), stderr=subprocess.STDOUT, env=env, start_new_session=True)
    r, pack, res = None, None, {"name": name, "case": c}
    try:
        for _ in range(90):
            s = open(d + "/sim.log", errors="replace").read()
            if "Startup script returned successfully" in s and ("home set" in s or late or c.get("gps_zone")):
                break
            time.sleep(1)
        else:
            raise RuntimeError("PX4 not ready")
        t_gps = time.time()
        bad = [k for k in ("MC_ROLLRATE_P", "EKF2_HGT_REF", "COM_FLTMODE2", "MIS_TAKEOFF_ALT", "EKF2_REQ_SACC", *c.get("set", {}))
               if abs(float(ob.px("param", "show", "-q", k).split()[-1]) - float(px[k])) > 1e-4]
        if bad:
            raise RuntimeError(f"settings not taken: {bad}")
        if not c.get("volts"):
            pack = subprocess.Popen([sys.executable, "-I", REPO + "/tools/flight_model/voltage.py", "--variant", variant, "--start", str(start_volts), "--csv", d + "/pack.csv"],
                                    env=dict(env, PX4_PARAM_BIN=ob.BUILD + "/bin/px4-param"))
        r = ob.Radio(d)
        r.on = True
        time.sleep(8)
        logic = ob.RadioLogic(r)
        time.sleep(1)
        presses, kind = 0, c.get("exit", "land")
        while not r.armed and presses < 8:          # no take-off: let the latch go, wait, press again, as a pilot would
            if presses:
                logic.move("alt")
                time.sleep(1)
                logic.move("pos")
                r.wait(lambda: False, 12)
            if late and time.time() - t_gps > late:
                ob.px("param", "set", "SIM_GPS_USED", 10)
                r.note("test: GPS on")
                late = 0
            logic.go()
            presses += 1
            r.wait(lambda: r.armed, 4)
        res["presses"], res["armed"] = presses, r.armed
        if r.armed:
            if kind == "gps_climb":
                r.wait(lambda: -r.z > 0.7, 20)
                ob.px("param", "set", "SIM_GPS_USED", 0)
                r.note("test: GPS LOST in the climb")
                time.sleep(30)
            else:
                q = Ready(alt, tilt_deg=15)
                ok = r.wait(lambda: q.update(time.time(), r.mode, r.armed, r.pos, r.att), 35)
                r.note("test: hovering" if ok else "test: NO STEADY HOVER: " + q.why)
                res["ready"] = "yes" if ok else q.why
                time.sleep(c.get("hover_s", 30))
            r.note("test: way out: " + kind)
            if kind == "land":
                logic.move("alt")
                time.sleep(0.5)
                logic.move("pos")
            elif kind == "landmode":
                logic.sb, logic.t_go = "land", None
                r.note("pilot: Land")
            elif kind == "kill":
                r.set("KILL (SA)", c5=2000)
            elif kind == "radio":
                r.on = False
            elif kind == "gps_hover":
                ob.px("param", "set", "SIM_GPS_USED", 0)
            res["motors_off"] = r.wait(lambda: not r.armed, 45)
            time.sleep(2)
    except Exception as e:  # noqa: BLE001
        res["error"] = str(e)
    finally:
        if pack:
            pack.terminate()
        if r:
            r.stop = True
        subprocess.run(["bash", REPO + "/sim/gazebo/stop_sim.sh"], capture_output=True)
        try:
            sim.wait(timeout=15)
        except subprocess.TimeoutExpired:
            sim.kill()
        for f, b in saved.items():
            open(f, "wb").write(b)
        shutil.rmtree(keep, ignore_errors=True)
    logs = [f for f in glob.glob(ob.ROOT + "/log/**/*.ulg", recursive=True) if os.path.getmtime(f) > t_start]
    if logs:
        shutil.copy(max(logs, key=os.path.getmtime), d + "/flight.ulg")
    json.dump(res, open(d + "/result.json", "w"), indent=1)


def score(d):
    """The marks of S28, from the simulator's true position."""
    import numpy as np
    from pyulog import ULog
    res = json.load(open(d + "/result.json"))
    alt = res["case"].get("alt", 1.5)
    if not os.path.exists(d + "/flight.ulg") or not res.get("armed"):
        res["score"] = {"outcome": "never armed" if not res.get("error") else "not flown"}
        return res
    u = ULog(d + "/flight.ulg", ["vehicle_status", "vehicle_local_position_groundtruth", "vehicle_attitude_groundtruth", "vehicle_attitude", "actuator_motors"])
    get = lambda n: next((x.data for x in u.data_list if x.name == n and x.multi_id == 0), None)  # noqa: E731
    s, g, q, m = get("vehicle_status"), get("vehicle_local_position_groundtruth"), get("vehicle_attitude_groundtruth") or get("vehicle_attitude"), get("actuator_motors")
    t = lambda x: x["timestamp"] / 1e6  # noqa: E731
    on = s["arming_state"] == 2
    a = t(s)[np.argmax(on)]
    after = np.where(~on & (t(s) > a))[0]
    off = t(s)[after[0]] if len(after) else t(s)[-1]
    h = np.median(g["z"][t(g) < a][-50:]) - g["z"]
    far = np.hypot(g["x"] - np.interp(a, t(g), g["x"]), g["y"] - np.interp(a, t(g), g["y"]))
    tilt = np.degrees(np.arccos(np.clip(1 - 2 * (q["q[1]"] ** 2 + q["q[2]"] ** 2), -1, 1)))
    hold = np.where((s["nav_state"] == 4) & on)[0]
    out_t = t(s)[hold[-1]] if len(hold) else off          # the last moment in Hold: the way out starts here
    up = np.where((t(g) > a) & (h > 0.8 * alt))[0]
    r = {"highest_m": round(float(h.max()), 2), "sideways_m": round(float(far[(t(g) > a) & (t(g) < out_t)].max()), 2),
         "sideways_with_landing_m": round(float(far[(t(g) > a) & (t(g) < off)].max()), 2), "tilt_deg": round(float(tilt[(t(q) > a) & (t(q) < off)].max()), 1),
         "tilt_at_end_deg": round(float(tilt[-20:].mean()), 1), "height_at_motors_off_m": round(float(np.interp(off, t(g), h)), 2), "motors_stopped": bool(len(after))}
    if len(up):
        k = (t(g) > t(g)[up[0]] + 8) & (t(g) < out_t)
        r["to_height_s"] = round(float(t(g)[up[0]] - a), 1)
        if k.sum() > 20:
            mk = (t(m) > t(g)[up[0]] + 8) & (t(m) < out_t)
            r |= {"height_m": round(float(h[k].mean()), 2), "height_min_max": [round(float(h[k].min()), 2), round(float(h[k].max()), 2)],
                  "height_off_m": round(float(abs(h[k] - alt).max()), 2), "moved_in_hover_m": round(float(np.hypot(g["x"][k] - g["x"][k][0], g["y"][k] - g["y"][k][0]).max()), 2),
                  "hover_command": round(float(np.mean([np.nan_to_num(m[f"control[{i}]"][mk]) for i in range(4)])), 3)}
    ok = {n: r.get(n) is not None and r[n] <= lim for n, lim in MARKS.items()}
    ok["landed"] = r["motors_stopped"] and r["tilt_at_end_deg"] < 20 and abs(r["height_at_motors_off_m"]) < 0.45
    r["missed"] = [n for n, v in ok.items() if not v]
    res["score"] = r
    return res


def main():
    out, cases = sys.argv[1], json.load(open(sys.argv[2]))
    cases = cases.get("cases", cases)
    if sys.argv[3] != "--score":
        fly(out, sys.argv[3], dict(cases[sys.argv[3]]))
    for n in [sys.argv[3]] if sys.argv[3] != "--score" else [n for n in cases if os.path.exists(f"{out}/{n}/result.json")]:
        res = score(f"{out}/{n}")
        json.dump(res, open(f"{out}/{n}/result.json", "w"), indent=1)
        s = res["score"]
        print(f"{n:24s}", "PASS" if s.get("missed") == [] else "miss " + ",".join(s.get("missed", [s.get("outcome", "?")])), json.dumps({k: s.get(k) for k in (
            "height_m", "height_off_m", "sideways_m", "tilt_deg", "hover_command", "height_at_motors_off_m", "tilt_at_end_deg")}), res.get("ready", ""), "presses", res.get("presses"), res.get("error", ""), flush=True)


if __name__ == "__main__":
    main()
