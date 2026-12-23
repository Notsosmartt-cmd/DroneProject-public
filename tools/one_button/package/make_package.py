"""The take-off package for the real drone, made from what was flown in the simulator (wiki problems S28 and H12).

    python -I tools/one_button/package/make_package.py            writes pixhawk-takeoff.params, takeoff_model.yml, pi-follow.txt, SHA256SUMS
    python -I tools/one_button/package/make_package.py --check    the files are still what the tested cases and the saved settings give

pixhawk-takeoff.params holds only what differs from the Pixhawk's last saved settings (QGroundControl: Parameters, Tools, Load from
file). It is made from the settings every one of the 60 take-offs flew (cases/sixty.json) and from takeoff_case.py's own additions.
Nothing here is on the drone or the radio, and nothing here writes to them.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS, REPO = HERE.parent, HERE.parents[2]
SAVED = REPO / "data/flight-review-2026-12-12-1333/pixhawk-after-tilt10-post-reboot-2026-12-13.params"
HOVER_PITCH = 10.38      # the drone hovers this far nose-up (finding 206); the model with its level turned (..._trim) holds the same

saved = {}
for ln in SAVED.read_text(encoding="utf-8").splitlines():
    p = ln.split()
    if len(p) >= 5 and not ln.startswith("#"):
        saved[p[2]] = (p[3], int(p[4]))
cases = json.loads((TOOLS / "cases/sixty.json").read_text(encoding="utf-8"))["cases"]
sets = {json.dumps(c["set"], sort_keys=True) for c in cases.values()}
assert len(sets) == 1 and all(c.get("trim") and c.get("alt", 1.5) == 1.5 for c in cases.values()), "the 60 did not all fly the same settings"
added = eval(re.search(r"^ADDED = (\{.*?\})", (TOOLS / "takeoff_case.py").read_text(encoding="utf-8"), re.M)[1])  # noqa: S307 (our own file)
want = {**added, **json.loads(sets.pop()), "MIS_TAKEOFF_ALT": 1.5, "EKF2_HGT_REF": 0,
        "SENS_BOARD_Y_OFF": round(float(saved["SENS_BOARD_Y_OFF"][0]) + HOVER_PITCH, 3)}
want.pop("RC_CHAN_CNT")            # the simulator's; on the drone it comes from the radio calibration
lines = ["# The one-button take-off as flown in the simulator (wiki: S28). Only what differs from the settings saved on 2026-12-13.",
         "# Save the Pixhawk's settings first. After loading: restart, read every line back, then the flight card's checks, propellers off."]
for k in sorted(want):
    old, kind = saved[k]
    if abs(float(old) - float(want[k])) > 1e-4:
        lines.append(f"1\t1\t{k}\t{want[k]}\t{kind}")
files = {"pixhawk-takeoff.params": "\n".join(lines) + "\n", "takeoff_model.yml": (TOOLS / "radio/takeoff_model_one.yml").read_bytes().decode()}
# what the Pi's program is started with on top of its own file (node/config/bench.conf), one key=value a line. takeoff_case.py reads this very
# file when a case flies with the real Pi ("pi": true).
files["pi-follow.txt"] = "\n".join([
    "# The Pi's program for a follow after the automatic take-off: bench.conf and these.",
    "# released 2026-12-19 for the bench tests and then the first real follow: first2 12 of 12, low33 8 of 8, first_pi 3 of 3 (finding 268)",
    "source=vision                     # the camera, not the scripted stand-in",
    "forward_enabled=true              # follows; false only turns toward the wearer",
    f"camera_pitch_deg={-(9.4 - HOVER_PITCH):.2f}           # 9.4 degrees down on the bench as measured in the real follows (+1.0 against the Pixhawk's level; was taken as 22, F27), less the level setting of pixhawk-takeoff.params",
    "camera_box_shift=100:17,130:36,200:39,285:41,325:71   # the chip's boxes sit too high: moved down by their height (D20); only together with the angle above",
    "# distance and height from the wearer's shoulders, and who they are when a wall hides half of them (F21; low14 and low15 8 of 8, line14 12 of 12)",
    "shoulder_model=/home/drone/models/yolo11n_pose_160_ncnn_model",
    "visual_height_upright=true",
    "find_by_place_trust=12",
    "tracker_same_head=true            # legs gone behind a wall all at once: still the same person (finding 254)",
    "identity_part_against=0.25        # half hidden, an answer against the followed person counts a quarter (L19)",
    "identity_alone_against=0.33       # nobody else in view: a refusal of the followed person counts a third (L20; the real clips: no more time on strangers)",
    "# lost close by: stay turned that way, look where they walked on to; brake sooner, keep 2.2 m when they turn round (finding 264)",
    "stay_with_s=4",
    "walk_on_deg_s=90",
    "walk_on_stay_s=3",
    "find_again_s=60                   # not found by the quick turn: hover and look right round for up to 60 s, then Hold (6 until 2026-12-20; the owner; F28)",
    "follow_standoff_m=4.0                # 4 m behind (2.5 until 2026-12-21): with the lens nearly level a nearer follow loses the wearer under the picture (finding 286); Gazebo far40_*: 12 of 12 safe and following, no long search",
    "follow_brake_react_s=0.3",
    "follow_catch_floor_m=2.2",
    "follow_catch_extra_m_s=0.5",
    "turned_back_m_s=2",
    "turned_within_m=3",
    "# two videos of every flight, from arming to 5 s after the motors stop, whoever flies (vision/flight_recorder.hpp)",
    "flight_videos=/home/drone/flight_videos",
    "# the Pi's own figures once a second into run_*_system.csv, CPU and warnings into the video (P12)",
    "system_log=true"]) + "\n"
card = HERE / "FLIGHT_CARD.md"
data = {n: t.encode() for n, t in files.items()} | ({card.name: card.read_bytes()} if card.exists() else {})
data["SHA256SUMS"] = "".join(f"{hashlib.sha256(b).hexdigest()}  {n}\n" for n, b in sorted(data.items())).encode()
if "--check" in sys.argv:
    bad = [n for n, b in data.items() if not (HERE / n).exists() or (HERE / n).read_bytes() != b]
    print("differs: " + ", ".join(bad) if bad else "the package is what was tested")
    sys.exit(bool(bad))
for n, b in data.items():
    (HERE / n).write_bytes(b)
print("\n".join(lines[2:]))
print(data["SHA256SUMS"].decode())
