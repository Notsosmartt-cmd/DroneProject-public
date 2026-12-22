"""Exam cases of a rebuilt real follow (problem S46), for Gazebo and the fast simulator, with the drone's settings of that day.
python -I rebuild_cases.py 40 [N_SEEDS]   reads sim/flights/real/rebuilt/walk_40.json, writes sim/flights/real/rebuilt/exam_40.json (private).
The walk is put in the frame of the drone as it was when Follow came on (its place and heading then), so the view at the start is the real one.
The template is the hardware session's flight-1 geometry case (gf1_line: the lens at its real place, trim, compass right, landmode)."""
import json, math, sys, numpy as np
R = "G:/DroneProject/sim/flights/real/rebuilt/"; C = "G:/DroneProject/tools/one_button/cases/"
STATE = {40: ("first-follows-2026-12-20", {"camera_pitch_deg": -11.62, "find_again_s": 0, "escape_unseen_s": 0}, 2.5),
         41: ("first-follows-2026-12-20", {"camera_pitch_deg": -11.62, "find_again_s": 0, "escape_unseen_s": 0}, 2.5),
         42: ("angle-fix-flown-2026-12-20", {"escape_unseen_s": 0}, 2.5), 43: ("angle-fix-flown-2026-12-20", {"escape_unseen_s": 0}, 2.5),
         44: ("follow-4m-2026-12-21", {"escape_unseen_s": 0}, 4.0), 45: ("follow-4m-2026-12-21", {"escape_unseen_s": 0}, 4.0)}
OWN = {"source", "forward_enabled", "shoulder_model", "flight_videos", "system_log", "camera_pitch_deg"}
FOLLOW_AT = 50.0          # Follow on at this simulator second in Gazebo (the radio's 20 s after arming, about 46 s, are over by then)
no = int(sys.argv[1]); n_seeds = int(sys.argv[2]) if len(sys.argv) > 2 else 8
w = json.load(open(R + "walk_%d.json" % no)); a, b = w["follow"]; dr = w["drone"]
y0 = math.radians(np.interp(a, dr["t"], np.unwrap(np.radians(dr["yaw_deg"])) * 180 / math.pi)); n0, e0 = np.interp(a, dr["t"], dr["n"]), np.interp(a, dr["t"], dr["e"])
t = np.array(w["t"]); N = np.array(w["n"]) - n0; E = np.array(w["e"]) - e0
ahead, right = N * math.cos(y0) + E * math.sin(y0), -N * math.sin(y0) + E * math.cos(y0)
state, extra, standoff = STATE[no]
lines = (ln.split("#")[0].strip() for ln in open("G:/DroneProject/data/save-states/%s/pi-follow.txt" % state, encoding="utf-8"))
node = {k: v for k, v in (ln.split("=", 1) for ln in lines if "=" in ln) if k not in OWN}
tpl = next(iter(json.load(open(C + "gf1_line.json"))["cases"].values()))
case = {k: v for k, v in tpl.items() if k not in ("person", "other", "seed", "node", "wind")}
case["node"] = {"shoulder_model": tpl["node"]["shoulder_model"], **node, **extra, "follow_standoff_m": standoff}
if "camera_box_shift" in node:
    case["node"].pop("camera_pitch_deg", None)          # takeoff_case.py tells the program 0.98 from camera_tilt 9.4 with trim
hover = round(float(-np.interp(a, dr["t"], dr["z"])), 1)          # the drone's height over the take-off spot when Follow came on
case.pop("early", None)            # Follow in a steady hover at the real height, as it was flown (the fast simulator's starts are made from these flights)
case.update(alt=hover, hover_s=3, camera_tilt=9.4, camera_yaw=-4.0, wind=1, follow_at_s=FOLLOW_AT, follow_s=round(b - a, 1))
case["person"] = {"about": "flight %d's walk, rebuilt from its video and the Pixhawk's path (S46)" % no, "path": [[round(float(x), 2), round(float(y), 2)] for x, y in zip(ahead, right)],
                  "times": [round(float(q - a), 2) for q in t], "start_s": FOLLOW_AT}
cases = {}
for i in range(n_seeds):
    c = json.loads(json.dumps(case)); c["seed"] = 46000 + no * 100 + i; cases["f%d_%02d" % (no, i + 1)] = c
about = ("2026-12-21, S46: flight %d rebuilt (walk_%d.json), save state %s as flown then%s, %.1f m asked; the lens at its real place (camera_tilt 9.4) turned 4 deg left (fitted on the walk); "
         "wind 1 m/s from the hover lean (a rough estimate); take-off to %.1f m and Follow on in that hover at the simulator's second %g, the walk timed from it. Private: the walk shows the yard's shape." % (no, no, state, " " + json.dumps(extra), standoff, hover, FOLLOW_AT))
json.dump({"about": about, "cases": cases}, open(R + "exam_%d.json" % no, "w"), indent=1)
print(about); print("start: wearer %.1f m ahead, %.1f m right of the drone; walk %d points, %.0f s" % (ahead[np.searchsorted(t, a)], right[np.searchsorted(t, a)], len(t), t[-1] - t[0]))
