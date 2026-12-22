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
  recording        a file in radio/: its channels are played in place of the program that acts as the radio (one press)
  slope            tilt of the ground under the drone in degrees, its direction drawn from the seed (or slope_dir: nose_up ...)
  trim             the autopilot's level turned to the hover attitude, 10.4 degrees nose-up; on the real drone
                   that is the Pixhawk's board pitch setting and rotor axes pointing straight up
  alt, set         take-off height (1.5); other settings {NAME: VALUE}
  person           {"bearing": deg from the nose, "away": m, "turned": deg from facing the drone}: the wearer stands there; "other": the same
                   for somebody in another top. With exit "handover": Follow is switched on in the hover and the Pi's program looks
                   round, finds the wearer and goes to the follow's distance and height (control/first_look.hpp)
                   walking all the time: {"path": [[ahead, right], ...] m from the take-off spot, "speed": m/s, "stops": {"2": 4}}, a closed
                   loop from the simulator's start on; stops: seconds standing at a point of the path (its number), facing as they came.
                   "crouch": [[from, to, down], ...]: between these simulator seconds they are sunk this many metres into the ground, over 1 s:
                   shorter in the picture and as wide as ever, as somebody who crouches (problem F21). The world's ground is half see-through and
                   hid nothing (low1 to low4, 2026-12-18): a solid patch of ground now lies wherever they crouch
  camera_tilt      the camera this far down on the frame, degrees (22 as measured; problem F18)
  camera_yaw       the camera turned this far off the nose, degrees clockwise (ours looks a little left: negative; problem F14). Only the
                   simulated camera turns; the Pi's program is told with "node": {"camera_yaw_deg": ...}
  wall             {"x", "y": m in the simulator's frame, "turned": deg, "h": m}: a wall 3 m wide that hides the wearer's legs (problem F21)
  node             other settings of the Pi's program {key: value}
  look             "textured": grass with a pattern on it, which the ground speed from the camera needs (problem F9)
  compass          "right" (needs "trim"): PX4's own simulated compass, from the true attitude and PX4's map of the field, and the autopilot's level
                   turned by SENS_BOARD_Y_OFF as on the real drone. Without it PX4 v1.18 reads Gazebo's compass a quarter turn off: nose-up
                   looks like leaning sideways and bends the heading by 20 degrees or more (finding 278)
  compass_off      [at rest, with the motors running], degrees clockwise (with "compass": "right"): how far the compass is off at the take-off
                   heading, as a steady field in the drone's own axes. About [41, 61] on the real drone on 2026-12-19 (finding 278)
  gps_off          true: take-off and hover with GPS; once Follow is taken PX4 gets the ground speed (EKF2_EV_CTRL 4) and 2 s later no GPS at
                   all (EKF2_GPS_CTRL 0), landing included. Needs "node": {"ground_flow": "true", "gf_send_odometry": "true", ...}
  pi               true: the Pi's program runs on the real Pi (192.168.50.2), with the drone's own settings file (bench.conf) and only the
                   settings in PI_ONLY changed. The PC plays the AI Camera: the person detector's boxes go with each picture, turned as
                   the mounted camera is, 15 a second, 95 ms old on arrival (finding 216); the shirt checks take what they take there
  exit             land (default: SB out of Position and back, throttle down), landmode, hold, radio, gps_hover, gps_climb, kill
  then             after a hand-over: land (default) or landmode (the Land switch, SC down, straight from Follow)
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
PI = "192.168.50.2"
PI_SSH = ["ssh.exe", "-i", "C:\\Users\\you\\.ssh\\drone_pi", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", "-o", "ServerAliveInterval=10", "drone@" + PI]
PI_ONLY = {"connection": "udpin://0.0.0.0:14540", "component": "groundstation", "frame_source": "network", "truth_port": 0, "person_height_m": 1.72}   # 1.72: the simulated figure
BAND = tuple(json.load(open(os.path.join(REPO, "sim", "flight_profile.json")))["follow"]["rungs"]["r25"]["band_m"])     # 1.8 to 3.2 m, as the ordinary follow
BACK_S = (5.0, 10.0)     # back in range after being too near, too far: within these seconds (ordinary follows: about 1 and up to 8.5)
SIM_DECL = 3.4      # PX4's map where the simulated lawn lies. The drone's saved one is its home's, 14 degrees away, and PX4 starts from it
DRAG = 0.063        # wind force per kg and m/s: an estimate (0.015 m2 of drag area at 5 m/s), no log to fit it to


def longest(t, bad):
    """the longest unbroken time, s"""
    best, since = 0.0, None
    for a, b in zip(t, bad):
        if b:
            since = a if since is None else since
            best = max(best, a - since)
        else:
            since = None
    return round(float(best), 1)


def walk(who):
    """(times, x, y, yaw) of a walker in the simulator's frame (x ahead of the drone at the start, y to its left), one lap. face_drone: they
    stand at the first point facing the drone (2026-12-17, the straight-line set). A corner
    takes a second, as people turn; a bend of less than 60 degrees is walked round without stopping. (Until walk10, 2026-12-16, the walker stood
    still for 0.3 s at every point of a circle, every 1.6 s, and the drone rocked after them.)"""
    if "times" in who:
        return timed_walk(who)
    pts = [(float(a), -float(b)) for a, b in who["path"]]
    v, stops = float(who["speed"]), {int(k): float(q) for k, q in who.get("stops", {}).items()}
    n = len(pts)
    head = [math.atan2(pts[(i + 1) % n][1] - pts[i][1], pts[(i + 1) % n][0] - pts[i][0]) for i in range(n)]
    T, t, yaw = [], 0.0, head[0]
    if who.get("face_drone"):           # standing at the first point facing the drone, as on the flight card; turned away when the walk begins
        yaw = math.atan2(-pts[0][1], -pts[0][0])
    for i in range(n + 1):
        j = i % n
        T.append((t, *pts[j], yaw))
        if i == n:
            break
        if stops.get(j):
            t += stops[j]
            T.append((t, *pts[j], yaw))
        turn = math.remainder(head[j] - yaw, 2 * math.pi)
        if 0.05 < abs(turn) < math.pi / 3 and not stops.get(j) and not os.environ.get("OLD_BENDS"):   # OLD_BENDS=1: score sets up to walk10 as flown
            yaw += turn
        elif abs(turn) > 0.05:
            yaw += turn
            t += max(0.3, abs(turn) / math.pi * 1.5)
            T.append((t, *pts[j], yaw))
        q = pts[(j + 1) % n]
        t += math.hypot(q[0] - pts[j][0], q[1] - pts[j][1]) / v
    if abs(math.remainder(head[0] - yaw, 2 * math.pi)) > 0.05:       # the lap ends facing as it began
        T.append((t + 1.0, *pts[0], yaw + math.remainder(head[0] - yaw, 2 * math.pi)))
    # a point every 0.2 s: Gazebo draws a smooth curve through the points, and with few of them the figure overshot its corners and came
    # back at 5 m/s (pi1, 2026-12-16)
    D = []
    for p, q in zip(T, T[1:]):
        k = max(1, math.ceil((q[0] - p[0]) / 0.2))
        D += [tuple(u + (w - u) * i / k for u, w in zip(p, q)) for i in range(k)]
    return D + [T[-1]]


def timed_walk(who):
    """A walk rebuilt from a real flight (problem S46): at path point i at simulator second start_s + times[i]. Before the first point's time they
    stand there facing the drone; after the last they stand where they ended (no loop). Facing: the way they move, held while they stand."""
    pts = [(float(a), -float(b)) for a, b in who["path"]]
    ts = [float(who.get("start_s", 0.0)) + float(q) for q in who["times"]]
    yaw, T = math.atan2(-pts[0][1], -pts[0][0]), []
    if ts[0] > 0:
        T.append((0.0, *pts[0], yaw))
    for i, (q, p) in enumerate(zip(ts, pts)):
        if i:
            dx, dy = p[0] - pts[i - 1][0], p[1] - pts[i - 1][1]
            if math.hypot(dx, dy) > 0.05:
                yaw = yaw + math.remainder(math.atan2(dy, dx) - yaw, 2 * math.pi)
        T.append((q, *p, yaw))
    return T + [(ts[-1] + 900.0, *pts[-1], yaw)]


def sunk(who, t):
    """how far the walker is down at this time, m"""
    return max([0.0] + [down * max(0.0, min(1.0, t - a, b - t)) for a, b, down in who.get("crouch", [])])


def where(who, sim_s):
    """The person in PX4's frame (north, east) at these simulator times; PX4's clock is the simulator's (lockstep)."""
    import numpy as np
    sim_s = np.asarray(sim_s, float)
    if "path" in who:
        T = np.array(walk(who))
        u = np.mod(sim_s, T[-1, 0])
        return np.interp(u, T[:, 0], T[:, 2]), np.interp(u, T[:, 0], T[:, 1])
    b = math.radians(-who["bearing"])
    return np.full(sim_s.shape, who["away"] * math.sin(b)), np.full(sim_s.shape, who["away"] * math.cos(b))


def world_file(c, rnd):
    """The lawn without its walking figures, with the case's wind and tilted ground."""
    import re
    base = "shirt_follow_mpfb" + ("_" + c["look"] if c.get("look") else "") if c.get("person") else "shirt_lawn"
    t = open(f"{REPO}/sim/gazebo/worlds/{base}.sdf", encoding="utf-8").read()
    if c.get("person"):
        for actor, who in (("target_blue", c["person"]), ("crosser_green", c.get("other") or {"bearing": 180, "away": 60, "turned": 0})):
            if "path" in who:
                # one walking trajectory, its steps tied to the ground covered (interpolate_x); standing is a step held still
                way = "".join(f"<waypoint><time>{q[0]:.3f}</time><pose>{q[1]:.3f} {q[2]:.3f} {1.0 - sunk(who, q[0]):.3f} 0 0 {q[3]:.4f}</pose></waypoint>" for q in walk(who))
                going = ('<script><loop>true</loop><delay_start>0</delay_start><auto_start>true</auto_start><trajectory id="0" type="walking">' + way + "</trajectory></script>")
                t, n = re.subn(rf'(<actor name="{actor}">.*?)<script>.*?</script>', lambda m: m[1] + going, t, count=1, flags=re.S)
                assert n == 1, actor
                continue
            b = math.radians(-who["bearing"])                    # the nose is +x, bearings run clockwise, the world's angles do not
            x, y = who["away"] * math.cos(b), who["away"] * math.sin(b)
            spot = f"{x:.3f} {y:.3f} 1.000 0 0 {math.atan2(-y, -x) + math.radians(who.get('turned', 0)):.4f}"
            still = ('<script><loop>true</loop><delay_start>0</delay_start><auto_start>true</auto_start><trajectory id="0" type="standing">'
                     f"<waypoint><time>0</time><pose>{spot}</pose></waypoint><waypoint><time>60</time><pose>{spot}</pose></waypoint></trajectory></script>")
            t, n = re.subn(rf'(<actor name="{actor}">.*?)<script>.*?</script>', lambda m: m[1] + still, t, count=1, flags=re.S)
            assert n == 1, actor
        t = re.sub(r'<model name="hide_box">.*?</model>', "", t, flags=re.S)
    else:
        t = re.sub(r"<actor .*?</actor>", "", t, flags=re.S)
    name, pose, extra = "takeoff_case", None, ""
    t = t.replace(f'<world name="{base}">', f'<world name="{name}">')
    if c.get("wind"):
        a = rnd.uniform(0, 2 * math.pi)
        extra += f"<wind><linear_velocity>{c['wind'] * math.cos(a):.3f} {c['wind'] * math.sin(a):.3f} 0</linear_velocity></wind>"
        c["wind_toward_deg"] = round(math.degrees(a))
    if c.get("slope"):
        a = {"nose_up": math.pi, "nose_down": 0.0, "left_down": -math.pi / 2, "right_down": math.pi / 2}.get(c.get("slope_dir"), rnd.uniform(-math.pi, math.pi))
        s = math.radians(c["slope"])
        roll, pitch = s * math.sin(a), s * math.cos(a)          # pitch > 0: nose down
        c["slope_nose_down_deg"], c["slope_right_down_deg"] = round(math.degrees(pitch), 1), round(math.degrees(roll), 1)
        # 16 m wide: until 2026-12-16 it was 4 m, and mix_50 of the sixty landed on its edge and fell off (57 degrees)
        extra += (f'<model name="slope"><static>true</static><pose>0 0 0.2 {roll:.4f} {pitch:.4f} 0</pose><link name="link">'
                  '<collision name="c"><geometry><box><size>16 16 0.02</size></box></geometry></collision>'
                  '<visual name="v"><geometry><box><size>16 16 0.02</size></box></geometry></visual></link></model>')
        pose = f"0,0,0.23,{roll:.4f},{pitch:.4f},0"
    if c.get("person", {}).get("crouch"):
        # under every place where they are down, 3 m round it: until low11 it lay round the last point only, and in low_4 they crouched on the way there
        T = walk(c["person"])
        on = [(p[1], p[2]) for p in T if sunk(c["person"], p[0] % T[-1][0]) > 0] or [(c["person"]["path"][-1][0], -c["person"]["path"][-1][1])]
        (x0, x1), (y0, y1) = ((min(v) - 3, max(v) + 3) for v in zip(*on))
        x, y = (x0 + x1) / 2, (y0 + y1) / 2
        extra += (f'<model name="patch"><static>true</static><pose>{x:.3f} {y:.3f} 0.005 0 0 0</pose><link name="link"><visual name="v"><cast_shadows>false</cast_shadows>'
                  f'<geometry><box><size>{x1 - x0:.2f} {y1 - y0:.2f} 0.02</size></box></geometry><material><ambient>0.3 0.5 0.13 1</ambient><diffuse>0.3 0.5 0.13 1</diffuse></material></visual></link></model>')
    if c.get("wall"):
        w = c["wall"]
        extra += (f'<model name="wall"><static>true</static><pose>{w["x"]:.3f} {w["y"]:.3f} {w["h"] / 2:.3f} 0 0 {math.radians(w.get("turned", 0)):.4f}</pose><link name="link">'
                  f'<visual name="v"><geometry><box><size>0.15 3 {w["h"]}</size></box></geometry><material><ambient>0.5 0.45 0.4 1</ambient><diffuse>0.6 0.55 0.5 1</diffuse></material></visual></link></model>')
    t = t.replace("</world>", extra + "</world>")
    open(f"{REPO}/sim/gazebo/worlds/{name}.sdf", "w", encoding="utf-8").write(t)
    return name, pose


def clock_rate():
    """Linux's second against a true one. WSL's time keeping stretches the clock that everything here runs by (0.925 on 2026-12-19, and it
    changes); the raw counter is right, and so is the Pi's clock. With the real Pi in the loop the simulator has to keep the Pi's time."""
    a, b = time.clock_gettime(time.CLOCK_MONOTONIC), time.clock_gettime(time.CLOCK_MONOTONIC_RAW)
    time.sleep(4)
    return (time.clock_gettime(time.CLOCK_MONOTONIC) - a) / (time.clock_gettime(time.CLOCK_MONOTONIC_RAW) - b)


class KeepTime:
    """Keeps Gazebo on true time while the real Pi is in the loop: Linux's clock does not only run slow, it changes within seconds (0.91 to 1.04
    in half a minute, 2026-12-19, 08:59; two flights set from one measurement before the start ran at 0.94). Every 2 s it is measured against the raw counter and Gazebo's
    real-time factor set to match. What it did is in clock.csv."""
    def __init__(self, world, env, d, rate):
        import threading
        self.stop, self.set = threading.Event(), 1 / rate
        self.ask = ["gz", "service", "-s", f"/world/{world}/set_physics", "--reqtype", "gz.msgs.Physics", "--reptype", "gz.msgs.Boolean", "--timeout", "1500", "--req"]
        self.env, self.log = env, open(d + "/clock.csv", "w")
        self.log.write("raw_s,linux_rate,real_time_factor,answer\n")
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()

    def run(self):
        now = lambda: (time.clock_gettime(time.CLOCK_MONOTONIC), time.clock_gettime(time.CLOCK_MONOTONIC_RAW))  # noqa: E731
        a = now()
        while not self.stop.wait(2):
            b = now()
            rate = (b[0] - a[0]) / (b[1] - a[1])
            a, said = b, ""
            want = min(1.2, max(0.9, 1 / rate))
            if abs(want - self.set) > 0.005:
                try:
                    q = subprocess.run(self.ask + [f"max_step_size: 0.004, real_time_factor: {want:.4f}"], env=self.env, capture_output=True, text=True, timeout=4)
                    said = (q.stdout + q.stderr).strip().replace("\n", " ")[:60]
                    if "true" in said:
                        self.set = want
                except subprocess.TimeoutExpired:
                    said = "no answer"
            self.log.write(f"{b[1]:.2f},{rate:.4f},{self.set:.4f},{said}\n")
            self.log.flush()


def iron(off):
    """The steady field in the drone's axes that turns the compass by this many degrees at the take-off heading (east; the field at the
    simulated place is 0.21 gauss along the ground, SIM_DECL east of north)"""
    a = [math.radians(90 - SIM_DECL + d) for d in (0, off)]
    return {"SIM_MAG_OFFSET_X": round(0.2136 * (math.cos(a[1]) - math.cos(a[0])), 4), "SIM_MAG_OFFSET_Y": round(0.2136 * (math.sin(a[0]) - math.sin(a[1])), 4)}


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
    px4 = HOME + ("/PX4-gpsnoise" if c.get("gps_zone") or c.get("noise_build") else "/PX4-Autopilot")
    os.environ["PX4_DIR"] = px4
    sys.path.insert(0, HERE)
    import one_button_test as ob
    from ready import Ready
    from real_params import load
    d = f"{out}/{name}"
    shutil.rmtree(d, ignore_errors=True)
    os.makedirs(d)
    rnd, alt = random.Random(c.get("seed", 1)), c.get("alt", 1.5)
    variant = VARIANT[c.get("turn", 0.6)] + ("_nomag" if c.get("compass") == "right" else "_trim" if c.get("trim") else "")
    world, pose = world_file(c, rnd)
    rate = clock_rate() if c.get("pi") else 1.0
    if c.get("pi"):
        w = f"{REPO}/sim/gazebo/worlds/{world}.sdf"
        t = open(w, encoding="utf-8").read()
        assert t.count("<real_time_factor>1.0</real_time_factor>") == 1
        open(w, "w", encoding="utf-8").write(t.replace("<real_time_factor>1.0<", f"<real_time_factor>{1 / rate:.4f}<"))
    late = c.get("gps_late", 0)
    px = {**load(), **ADDED, "EKF2_EV_CTRL": 0, "MIS_TAKEOFF_ALT": alt, "SIM_GPS_USED": 0 if late else 10, **c.get("set", {})}
    if c.get("compass") == "right":
        assert c.get("trim") and c.get("turn", 0.6) == 0.6, "the model without Gazebo's compass is made for these only"
        px |= {"SENS_EN_MAGSIM": 1, "SENS_BOARD_Y_OFF": 10.38, "EKF2_MAG_DECL": SIM_DECL, **iron(c.get("compass_off", [0, 0])[0])}
    if c.get("gps_zone"):
        px["SIM_GPS_ZONE"] = c["gps_zone"]
    start_volts = c.get("volts") or c.get("pack") or 12.0
    env = dict(os.environ, GZ_PARTITION="px4sim", SIM_PARAMS=" ".join(f"{k}={v}" for k, v in px.items()), SIM_VOLTS=str(start_volts),
               BARO_ERROR="table" if c.get("baro") else "off", BARO_ARGS=f"--seed {c.get('seed', 1)} --csv {d}/baro.csv")
    if c.get("camera_tilt"):
        env["ASBUILT_TILT"] = str(c["camera_tilt"])
    if c.get("camera_yaw"):
        env["ASBUILT_YAW"] = str(c["camera_yaw"])
    if pose:
        env["PX4_GZ_MODEL_POSE"] = pose
    if c.get("wind"):
        env["SIM_SERVER_CONFIG"] = server_config(c, d, px4)
    # a case left over from a session that was stopped would fly against this one (2026-12-16 00:21)
    for p in subprocess.run(["pgrep", "-f", "^(timeout .*)?python3 -P .*takeoff_case.py"], capture_output=True, text=True).stdout.split():
        if int(p) not in (os.getpid(), os.getppid()):
            subprocess.run(["kill", "-9", p])
    subprocess.run(["bash", REPO + "/sim/gazebo/stop_sim.sh"], capture_output=True)
    # PX4's own saved settings, kept on disk during the flight: a flight that was cut off leaves them for the next one to put back
    keep = ob.ROOT + "/takeoff_case_saved"
    for f in glob.glob(keep + "/*.bson"):
        shutil.copy(f, ob.ROOT)
    saved = {f: open(f, "rb").read() for f in glob.glob(ob.ROOT + "/parameters*.bson")}
    os.makedirs(keep, exist_ok=True)
    for f in saved:
        shutil.copy(f, keep)
    # the missions and fence stored by earlier work (the house's fence, uploaded for the patrol) stand aside during the flight: with
    # GPS height left out PX4 loads the fence before it knows where it is, keeps it, and refuses to arm out here (2026-12-16)
    store, aside = ob.ROOT + "/dataman", ob.ROOT + "/dataman_aside"
    if os.path.exists(store) and not os.path.exists(aside):
        os.rename(store, aside)
    t_start = time.time()
    sim = subprocess.Popen(["bash", REPO + "/sim/gazebo/run_sim.sh", "--world", world, "--variant", variant, "--headless", "--no-qgc", *(["--camera", "asbuilt"] if c.get("person") else []), *(["--pi-host", PI] if c.get("pi") else [])],
                           stdout=open(d + "/sim.log", "w"), stderr=subprocess.STDOUT, env=env, start_new_session=True)
    r, pack, node, sender, res = None, None, None, None, {"name": name, "case": c}
    keeper = None
    try:
        for _ in range(90):
            s = open(d + "/sim.log", errors="replace").read()
            if "Startup script returned successfully" in s and ("home set" in s or late or c.get("gps_zone")):
                break
            time.sleep(1)
        else:
            raise RuntimeError("PX4 not ready")
        keeper = KeepTime(world, env, d, rate) if c.get("pi") else None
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
        if c.get("recording"):                      # the channels the radio's own firmware made of the pilot's switches (radio/test_model.sh)
            rows = [[float(x) for x in ln.split(",")] for ln in open(f"{REPO}/tools/one_button/radio/{c['recording']}")]
            time.sleep(c.get("wait", 30))
            r.note("radio: the recording starts")
            t_rec, t_rec0 = time.time(), rows[0][0]
            for row in rows:
                time.sleep(max(0.0, t_rec + row[0] - t_rec0 - time.time()))
                r.ch[:] = [int(v) for v in row[1:9]]
                res["armed"] = res.get("armed", False) or r.armed
            res.update(presses=1, ready="not looked at", motors_off=not r.armed)
            raise StopIteration
        logic = ob.RadioLogic(r)
        time.sleep(1)
        presses, kind = 0, c.get("exit", "land")
        if kind == "handover":
            # the camera as mounted is 22 degrees down from the frame; the autopilot's level is the hover attitude when trimmed, so
            # against that the camera looks 22 - 10.4 degrees down, and the node must be told so
            down = float(c.get("camera_tilt", 22.0)) - (10.38 if c.get("trim") or "SENS_BOARD_Y_OFF" in c.get("set", {}) else 0.0)
            keys = {"source": "vision", "component": "groundstation", "world": world, "forward_enabled": "true", "auto_takeoff": "false", "start_offboard": "false",
                    "start_at_home": "false", "standby": "true", "camera_topic": f"/world/{world}/model/qav250_0/link/camera_link/sensor/camera/image",
                    "image_width": 960, "image_height": 1280, "camera_fx": 979.8, "camera_pitch_deg": -down, "camera_above_body_m": 0.045, "camera_ahead_of_body_m": 0.08,
                    "person_height_m": 1.72, "follow_standoff_m": 2.5, "hold_alt_m": 2, "engage_height": "goal", "first_look_deg_s": 20, "first_look_s": 45, "first_approach_m_s": 0.8, "takeover_seen_only": "true", "takeover_min_empty_s": 0.5, "find_again_s": 30, "escape_unseen_s": 3,
                    "vision_min_period_s": 0.06, "vision_extra_delay_s": 0.15,          # measured on the Pi 2026-12-16: 95 ms old on arrival, shirt check 14-40 ms
                    "run_s": 0, "log_dir": d, **c.get("node", {}),
                    # the person finder on the graphics card, for several flights at once (S34); set by takeoff_slots.py
                    **({"detector_server": os.environ["SIM_DETECTOR"]} if os.environ.get("SIM_DETECTOR") else {})}
            res["node"] = {k: v for k, v in keys.items() if k != "log_dir"}
            build = os.environ.get("NODE_BUILD", HOME + "/build/" + c.get("build", "shirt_node_first14"))
            if c.get("pi"):
                subprocess.run(PI_SSH + ["pkill -x shirt_node; rm -rf ~/node_logs/loop; mkdir -p ~/node_logs/loop"], capture_output=True, timeout=30)
                sender = subprocess.Popen([HOME + "/build/shirt_node_pi2/frame_sender", PI, *(["detector_server=" + os.environ["SIM_DETECTOR"]] if os.environ.get("SIM_DETECTOR") else []), "topic=" + keys["camera_topic"], "every=2", f"age_s={0.095 * rate:.4f}", "roll=90",
                                           "detector_model=" + REPO + "/sources/downloads/yolo/ncnn/yolo11n_640_ncnn_model"], stdout=open(d + "/sender.txt", "w"), stderr=subprocess.STDOUT, env=env)
                flown = dict(ln.split("#")[0].strip().split("=", 1) for ln in open(HERE + "/package/pi-follow.txt") if "=" in ln.split("#")[0])
                if c.get("camera_tilt"):
                    flown["camera_pitch_deg"] = round(-down, 2)
                mine = {**flown, **PI_ONLY, "log_dir": "/home/drone/node_logs/loop", **c.get("node", {})}
                res["linux_clock_rate"] = round(rate, 4)
                res["node"] = {"on": "the Pi", "file": "bench.conf", **mine}
                node = subprocess.Popen(PI_SSH + ["cd ~/node_src && vcgencmd get_throttled && exec ./build/node/shirt_node node/config/bench.conf " + " ".join(f"{k}={v}" for k, v in mine.items())],
                                        stdout=open(d + "/node.txt", "w"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
            else:
                node = subprocess.Popen([build + "/shirt_node", REPO + "/node/config/sim.conf", *(f"{k}={v}" for k, v in keys.items())],
                                    stdout=open(d + "/node.txt", "w"), stderr=subprocess.STDOUT, env=env)
            if not r.wait(lambda: "waiting for the pilot" in open(d + "/node.txt", errors="replace").read(), 60):
                raise RuntimeError("the Pi's program did not get ready")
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
            if c.get("compass_off"):
                for k, v in iron(c["compass_off"][1]).items():
                    ob.px("param", "set", k, v)
                r.note("test: motors running, the compass off by its second figure")
            if kind == "gps_climb":
                r.wait(lambda: -r.z > 0.7, 20)
                ob.px("param", "set", "SIM_GPS_USED", 0)
                r.note("test: GPS LOST in the climb")
                time.sleep(30)
            else:
                if c.get("early"):
                    # take-off and detection together (the owner, 2026-12-16): the pilot puts Follow on as soon as the drone is off the ground
                    logic.early = True
                    ok = r.wait(lambda: -r.z > 0.7, 25)
                    r.note("test: off the ground" if ok else "test: NOT OFF THE GROUND")
                    time.sleep(0.5)
                q = Ready(alt, tilt_deg=15)
                ok = ok if c.get("early") else r.wait(lambda: q.update(time.time(), r.mode, r.armed, r.pos, r.att), 35)
                r.note("test: hovering" if ok else "test: NO STEADY HOVER: " + q.why)
                res["ready"] = "yes" if ok else q.why
                time.sleep(0 if c.get("early") else c.get("hover_s", 30))
                if c.get("follow_at_s"):        # a timed walk (S46): Follow on at this simulator second, as the walk was timed
                    r.wait(lambda: (r.boot_s or 0) >= c["follow_at_s"], 120)
                    r.note("test: the simulator's second %.1f" % (r.boot_s or 0))
            if kind == "handover":
                logic.set_follow(True)
                res["follow_taken"] = r.wait(lambda: r.mode == "Offboard", 25)          # the radio lets it through when its 20 s are over
                t_follow = time.time()
                if c.get("gps_off"):
                    ob.px("param", "set", "EKF2_EV_CTRL", 4)
                    time.sleep(2)
                    ob.px("param", "set", "EKF2_GPS_CTRL", 0)
                    r.note("test: GPS off, the ground speed in its place")
                    res["gps_off"] = [ob.px("param", "show", "-q", k).split()[-1] for k in ("EKF2_EV_CTRL", "EKF2_GPS_CTRL")]
                time.sleep(max(0.0, c.get("follow_s", 75) - (time.time() - t_follow)))
                res["still_following"] = r.mode == "Offboard"
                logic.set_follow(False) if c.get("then") != "landmode" else None   # the Land switch puts Follow off itself
                time.sleep(0 if c.get("then") == "landmode" else 3)
                kind = c.get("then", "land")
            r.note("test: way out: " + kind)
            if kind == "land":
                logic.move("alt")
                time.sleep(0.5)
                logic.move("pos")
            elif kind == "landmode" and c.get("then") == "landmode":
                logic.land = True                    # the Land switch of the radio file (SC down), straight from Follow
                r.note("pilot: Land switch (SC down)")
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
    except StopIteration:
        pass
    except Exception as e:  # noqa: BLE001
        res["error"] = str(e)
    finally:
        if keeper:
            keeper.stop.set()
        if pack:
            pack.terminate()
        if c.get("pi") and node:
            subprocess.run(PI_SSH + ["pkill -INT -x shirt_node; sleep 2; pkill -x shirt_node; vcgencmd measure_temp; vcgencmd get_throttled"], stdout=open(d + "/pi_after.txt", "w"), stderr=subprocess.STDOUT, timeout=40)
            win = subprocess.run(["wslpath", "-w", d], capture_output=True, text=True).stdout.strip()
            subprocess.run(["scp.exe", "-q", *PI_SSH[1:5], f"drone@{PI}:/home/drone/node_logs/loop/*", win], capture_output=True, timeout=90)
        if sender:
            sender.terminate()
        if node:
            node.kill()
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
        if os.path.exists(aside):
            os.replace(aside, store)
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
    if res["case"].get("exit") == "handover":
        r["handover"] = handover(d, res, t(g) , g, s, q)
    # the marks since 2026-12-16 (the owner: up in the air and able to scan is enough, the Pi corrects from there)
    lohi = r.get("height_min_max")
    safe = {"height": lohi is not None and lohi[0] >= 1.0 and lohi[1] <= 3.0, "place": r["sideways_m"] <= 3.0, "tilt": r["tilt_deg"] <= 25.0, "landed": ok["landed"]}
    r["safe_missed"] = [n for n, v in safe.items() if not v]
    res["score"] = r
    return res


def handover(d, res, tg, g, s, q):
    """What the Pi's program made of it: when it saw the wearer, and the true distance and height from then on."""
    import re

    import numpy as np
    ts, off = s["timestamp"] / 1e6, np.where(s["nav_state"] == 14)[0]
    txt = open(d + "/node.txt", errors="replace").read()
    h = {"taken": bool(res.get("follow_taken")), "still_following": bool(res.get("still_following"))}
    if not len(off):
        return h
    a, b = ts[off[0]], ts[off[-1]]
    # the Land switch ends the follow: after the landing PX4 shows Offboard again (disarmed), and the time on the ground beside the
    # wearer counted as too near (line4 line_08, 2026-12-17)
    land = np.where((s["nav_state"] == 18) & (ts > a))[0]
    b = min(b, ts[land[0]]) if len(land) else b
    start = np.median(g["z"][:50])
    # everybody's true place in PX4's frame, from the same description the world was made from
    people = {k: p for k, p in (("w", res["case"]["person"]), ("o", res["case"].get("other"))) if p}
    gx, gy = g["x"] - g["x"][0], g["y"] - g["y"][0]
    gap = {k: np.hypot(gx - q[0], gy - q[1]) for k, p in people.items() for q in [where(p, tg)]}
    to, w, o = gap.get, "w", "o" if "o" in gap else None
    m = re.search(r"\[ *([\d.]+)\].*tracking engaged", txt), re.search(r"\[ *([\d.]+)\].*-> tracking", txt)
    k, last = (tg > a) & (tg < b), (tg > b - 20) & (tg < b)
    h |= {"first_seen_s": round(float(m[1][1]) - float(m[0][1]), 1) if all(m) else None, "height_at_start_m": round(float(start - np.interp(a, tg, g["z"])), 2),
          "away_at_start_m": round(float(np.interp(a, tg, to(w))), 2), "nearest_m": round(float(to(w)[k].min()), 2), "followed_s": round(float(b - a), 1)}
    up_by = (tg > a + 15) & (tg < b)
    h["lowest_m"] = round(float((start - g["z"][up_by]).min()), 2) if up_by.any() else None      # never down on somebody crouching (F21)
    if last.sum() > 50:
        z, r_ = start - g["z"][last], to(w)[last]
        h |= {"height_m": [round(float(v), 2) for v in (z.min(), np.median(z), z.max())], "distance_m": [round(float(v), 2) for v in (r_.min(), np.median(r_), r_.max())]}
        if o:
            h["nearer_the_other"] = bool(np.median(to(o)[last]) < np.median(r_))
        if "path" in res["case"]["person"]:
            # a walker: the same band as the ordinary follow (sim/flight_profile.json), from 15 s after the first sight; under the drone
            # counts as near only when it is not well over their head
            seen = a + (h["first_seen_s"] or 0) + 15
            j = (tg > seen) & (tg < b)
            r2, up = gap["w"][k], start - g["z"][k] - 1.72
            h["in_band_pct"] = round(100 * float(((gap["w"][j] >= BAND[0]) & (gap["w"][j] <= BAND[1])).mean()), 1) if j.sum() else None
            under = r2 < 1.0
            h["over_head_m"] = round(float(up[under].min()), 2) if under.any() else None
            # the owner, 2026-12-16: coming too near is no fault in itself, as long as the drone corrects and is back in range. So: how long
            # each time too near and too far lasted, and whether it could have touched them
            h["too_near_s"], h["too_far_s"] = longest(tg[j], gap["w"][j] < BAND[0]), longest(tg[j], gap["w"][j] > BAND[1])
            h["touch"] = bool(((r2 < 0.5) & (up < 0.3)).any())
            h["close_ok"] = bool(not h["touch"] and h["too_near_s"] <= BACK_S[0] and h["too_far_s"] <= BACK_S[1])
            h["walked_m"] = round(float(np.hypot(np.diff(where(res["case"]["person"], tg[k])[0]), np.diff(where(res["case"]["person"], tg[k])[1])).sum()), 1)
            # the owner, 2026-12-17: judged on recovery, not on the share of time in range (still reported). Good: still following at the end,
            # found, the height right, every time too near back within 5 s and too far within 10 s, never able to touch them, at least 1.0 m
            # over the head whenever they pass under the drone, and not with the other person.
            h["clear_ok"] = h["over_head_m"] is None or h["over_head_m"] >= 1.0
            h["ok"] = bool(h["still_following"] and h["first_seen_s"] is not None and 1.7 <= np.median(z) <= 2.3
                           and h["close_ok"] and h["clear_ok"] and not h.get("nearer_the_other"))
            return h
        h["ok"] = bool(h["still_following"] and 1.7 <= np.median(z) <= 2.3 and 2.0 <= np.median(r_) <= 3.0 and h["nearest_m"] >= 1.0 and not h.get("nearer_the_other"))
    return h


def main():
    out, cases = sys.argv[1], json.load(open(sys.argv[2]))
    cases = cases.get("cases", cases)
    if sys.argv[3] != "--score":
        # flown with its logs on Linux's own disk, copied here afterwards: G: is a hard disk, and while Windows defragmented it (walk7,
        # 2026-12-16, 18:19 to 19:00) the simulator waited 3 to 4 s for its own log lines and PX4 lost its barometer
        name, near = sys.argv[3], HOME + "/takeoff_runs"
        try:
            fly(near, name, dict(cases[name]))
        finally:
            if os.path.isdir(f"{near}/{name}"):
                shutil.rmtree(f"{out}/{name}", ignore_errors=True)
                shutil.copytree(f"{near}/{name}", f"{out}/{name}", copy_function=shutil.copyfile)
                shutil.rmtree(f"{near}/{name}")
    for n in [sys.argv[3]] if sys.argv[3] != "--score" else [n for n in cases if os.path.exists(f"{out}/{n}/result.json")]:
        res = score(f"{out}/{n}")
        json.dump(res, open(f"{out}/{n}/result.json", "w"), indent=1)
        s = res["score"]
        print(f"{n:24s}", "safe" if s.get("safe_missed") == [] else "NOT SAFE " + ",".join(s.get("safe_missed", ["?"])), "|", "PASS" if s.get("missed") == [] else "miss " + ",".join(s.get("missed", [s.get("outcome", "?")])), json.dumps({k: s.get(k) for k in (
            "handover", "height_m", "height_off_m", "sideways_m", "tilt_deg", "hover_command", "height_at_motors_off_m", "tilt_at_end_deg")}), res.get("ready", ""), "presses", res.get("presses"), res.get("error", ""), flush=True)


if __name__ == "__main__":
    main()
