"""Gazebo cases for the farther follow (the owner, 2026-12-21): the lens at its real place (camera_tilt 9.4), the chip's turned detector (fly with
SIM_DETECTOR_TURNED=1), the box shift and search 60 s as on the drone, build shirt_node_boxshift. usage: make_standoff_cases.py STANDOFF
Writes far<S>_line (8 straight walks, line22's last 4 and walk-free seeds), far<S>_walk (8 turning walks of walk53 not flown in fix1), far<S>_low (4 of low33),
and farnow (the drone as it is: standoff 2.5, 4 walks of walk53), all with new seeds."""
import copy, json, sys
C = "G:/DroneProject/tools/one_button/cases/"; L = lambda n: json.load(open(C + n + ".json", encoding="utf-8"))["cases"]
T = L("box1_moved"); t = T[list(T)[0]]; S = float(sys.argv[1]); tag = ("%.1f" % S).replace(".", "")
NODE = {"camera_box_shift": "100:17,130:36,200:39,285:41,325:71", "find_again_s": 60, "escape_unseen_s": 0}
def make(src, keys, extra, about, name, seed_add):
    out = {}
    for k in keys:
        c = copy.deepcopy(L(src)[k]); n = copy.deepcopy(t["node"]); n.update(NODE); n.update(extra)
        c.update({"trim": True, "compass": "right", "build": "shirt_node_boxshift", "then": "landmode", "exit": "handover", "camera_tilt": 9.4, "node": n, "set": t["set"]})
        c["seed"] = c.get("seed", 1) + seed_add; out[k] = c
    json.dump({"about": about, "cases": out}, open(C + name + ".json", "w", encoding="utf-8"), indent=1); print(name, len(out))
note = "2026-12-21, finding 286: the lens at its real place, chip's detector, box shift, search 60 s, the drone's settings; new seeds. "
make("walk53", list(L("walk53"))[12:20], {"follow_standoff_m": S}, note + "Follow at %.1f m, 2.0 m up. Turning walks." % S, "far%s_walk" % tag, 50000)
make("line22", list(L("line22"))[:8], {"follow_standoff_m": S}, note + "Follow at %.1f m. Straight walks." % S, "far%s_line" % tag, 50000)
make("low33", list(L("low33"))[4:8], {"follow_standoff_m": S}, note + "Follow at %.1f m. Crouches and walls." % S, "far%s_low" % tag, 50000)
if not __import__("os").path.exists(C + "farnow.json"):
    make("walk53", list(L("walk53"))[20:24], {}, note + "Control: the drone as it is now (2.5 m); should lose the wearer under the picture as flight 43 did.", "farnow", 50000)
