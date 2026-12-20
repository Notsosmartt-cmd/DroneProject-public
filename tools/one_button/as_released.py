"""Cases with exactly the settings the drone flies (package/pi-follow.txt), and a check that a set has them.

    python -I tools/one_button/as_released.py FROM.json TO.json [KEY=VALUE ...]   FROM's cases with the package's settings, then these on top
    python -I tools/one_button/as_released.py --check SET [SET ...]               what differs from the package, in the case file and as flown

On 2026-12-19 two sets called "the drone's settings" had been copied from an older one without the package's search settings, and 36 pairs of
flights compared the wrong things (finding 270). What the simulator sets for itself (camera, models' places) is left out of both."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OWN = {"source", "forward_enabled", "camera_pitch_deg", "shoulder_model", "flight_videos"}     # given by takeoff_case.py, or only on the Pi
MODEL = str(REPO / "sources/downloads/yolo/ncnn/yolo11n_pose_160_ncnn_model").replace("\\", "/")
MODEL = "/mnt/" + MODEL[0].lower() + MODEL[2:] if MODEL[1:2] == ":" else MODEL


def package():
    lines = (ln.split("#")[0].strip() for ln in (HERE / "package/pi-follow.txt").read_text(encoding="utf-8").splitlines())
    return {k: v for k, v in (ln.split("=", 1) for ln in lines if "=" in ln) if k not in OWN}


def same(a, b):
    try:
        return float(a) == float(b)
    except (TypeError, ValueError):
        return str(a).lower() == str(b).lower()


# what the simulator gives the program on purpose and the drone has otherwise: the place, the camera, the models, the speed of the Pi, the figure
SIM_ONLY = {"component", "world", "auto_takeoff", "start_offboard", "start_at_home", "standby", "camera_topic", "run_s", "log_dir", "detector_server", "person_height_m", "vision_min_period_s",
            "vision_extra_delay_s", "truth_port", "ground_flow", "gf_scale", "gf_min_period_s", "gf_height_offset_m", "gf_send_odometry"}


# given by takeoff_case.py and fly.py to every flight of their own accord, and off on the drone when no file there names them: new sets say so
UNNAMED = {"find_again_s": 0, "escape_unseen_s": 0}
REAL_TILT = 9.4      # the real lens, degrees down on the frame (problem F27; data/known-good-2026-12-20c)


def not_on_drone(node):
    """The other way round: what a simulated flight gave the program and the drone lacks. On 2026-12-20 the real drone gave up looking after 6 s:
    find_again_s 30 was in every simulated flight since walk30 and in no file on the drone (flight 41)."""
    conf = (ln.split("#")[0].strip() for ln in (REPO / "node/config/bench.conf").read_text(encoding="utf-8").splitlines())
    drone = {**{k.strip(): v.strip() for k, v in (ln.split("=", 1) for ln in conf if "=" in ln)}, **package()}
    return {k: f"{v}, on the drone {drone.get(k, 'missing')}" for k, v in node.items() if k not in OWN | SIM_ONLY and not same(v, drone.get(k, UNNAMED.get(k)))}


def differs(node):
    return {k: node.get(k, "missing") for k, v in package().items() if not same(node.get(k), v)}


def main(a):
    if a[:1] == ["--check"]:
        bad = 0
        for s in a[1:]:
            cases = json.loads((HERE / f"cases/{s}.json").read_text(encoding="utf-8"))["cases"]
            for what, get in (("case file", lambda k, c: c.get("node", {})), ("as flown", lambda k, c: flown(s, k))):
                seen = {}
                for k, c in cases.items():
                    if not c.get("pi") and (n := get(k, c)) is not None:
                        seen.setdefault(json.dumps(differs(n), sort_keys=True), []).append(k)
                for d, ks in seen.items():
                    bad += d != "{}"
                    print(f"{s} {what}: {len(ks)} cases", "as released" if d == "{}" else "DIFFER: " + d)
                seen = {}
                for k, c in cases.items():
                    if what == "as flown" and not c.get("pi") and (n := get(k, c)) is not None and (m := not_on_drone(n)):
                        seen.setdefault(json.dumps(m, sort_keys=True), []).append(k)
                for d, ks in seen.items():
                    bad += 1
                    print(f"{s} as flown: {len(ks)} cases had settings THE DRONE DOES NOT HAVE: {d}")
        return bad > 0
    src, dst, more = a[0], a[1], dict(x.split("=", 1) for x in a[2:])
    d = json.loads(Path(src).read_text(encoding="utf-8"))
    for c in d["cases"].values():
        c["node"] = {"shoulder_model": MODEL, **UNNAMED, **package(), **more}
        if "camera_box_shift" in c["node"]:
            # the drone's camera_pitch_deg (0.98 since 2026-12-20, 15:20) belongs to its lens at 9.4 degrees down on the frame: the simulated lens is put
            # there and the program told by takeoff_case.py; the box shift needs the chip's fault in the simulated detector (takeoff_slots.py sees to it)
            c["camera_tilt"] = REAL_TILT
    Path(dst).write_text(json.dumps(d, indent=1), encoding="utf-8")
    return 0


def flown(s, k):
    f = REPO / f"sim/flights/takeoff/{s}/{k}/result.json"
    return json.loads(f.read_text(encoding="utf-8")).get("node") if f.exists() else None


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) if len(sys.argv) > 1 else __doc__)
