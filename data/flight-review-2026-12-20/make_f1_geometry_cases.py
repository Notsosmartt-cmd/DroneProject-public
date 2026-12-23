"""Gazebo cases for the owner's test of 2026-12-21: flight 1's real geometry on the corrected code (finding 290). Three arms, all new seeds (+70000),
camera at its real place (camera_tilt 9.4), fly with SIM_DETECTOR_TURNED=1 (the chip's boxes, too high as on the drone), build shirt_node_boxshift:
  g32 = follow 3.2 m at 1.8 m up, the drone's code and settings otherwise (box shift, search 60 s)
  g40 = follow 4.0 m at 2.0 m up: the drone as it is now
  gf1 = flight 1 as it flew: camera_pitch_deg -11.62, no box shift, the search before F28, 2.5 m asked (expected: about 4.4 m true and 1.85 m up)
Each arm: _line 8 straight walks (line22, normal pace), _fast 8 straight walks at 1.5 times the pace (symfast_now's walks, S41), _low 4 crouches and walls (low33), _walk 6 turning walks (walk53)."""
import copy, json
C = "G:/DroneProject/tools/one_button/cases/"; WT = "G:/DroneProject/worktrees/follow/tools/one_button/cases/"
L = lambda n, d=C: json.load(open(d + n + ".json", encoding="utf-8"))["cases"]
T = L("box1_moved"); t = T[list(T)[0]]
NEW = {"camera_box_shift": "100:17,130:36,200:39,285:41,325:71", "find_again_s": 60, "escape_unseen_s": 0}
ARMS = {"g32": dict(NEW, follow_standoff_m=3.2, hold_alt_m=1.8), "g40": dict(NEW, follow_standoff_m=4.0, hold_alt_m=2.0), "gf1": {"camera_pitch_deg": -11.62}}   # with find_again_s 0 and escape_unseen_s 0, as the drone had then (F28)
SRC = {"line": (L("line22"), list(L("line22"))[4:12]), "fast": (L("symfast_now", WT), list(L("symfast_now", WT))[:8]), "low": (L("low33"), list(L("low33"))[:4]), "walk": (L("walk53"), list(L("walk53"))[12:18])}
for arm, extra in ARMS.items():
    for part, (src, keys) in SRC.items():
        out = {}
        for k in keys:
            c = copy.deepcopy(src[k]); n = copy.deepcopy(t["node"]); n.update(extra)
            if arm == "gf1":
                for x in ("camera_box_shift", "follow_standoff_m", "hold_alt_m"): n.pop(x, None)
                n.update(find_again_s=0, escape_unseen_s=0)
            c.update({"trim": True, "compass": "right", "build": "shirt_node_boxshift", "then": "landmode", "exit": "handover", "camera_tilt": 9.4, "node": n, "set": t["set"]})
            c["seed"] = c.get("seed", 1) + 70000; out[k] = c
        about = "2026-12-21, finding 290 (the owner's go): arm %s %s; walks %s; new seeds." % (arm, json.dumps(extra), part)
        json.dump({"about": about, "cases": out}, open(C + "%s_%s.json" % (arm, part), "w", encoding="utf-8"), indent=1); print(arm, part, len(out), [out[k]["person"].get("speed") for k in out])
