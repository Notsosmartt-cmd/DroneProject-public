#!/usr/bin/env python3
"""The shared flight profile: one camera, one flight height and one follow distance for the simulator, the node,
the truth tools and the render defaults (sim/flight_profile.json; written 2026-12-09, audit finding 81).

    python3 -I tools/flight_profile.py --show                 the profile with the figures worked out from it
    python3 -I tools/flight_profile.py --sync                 write the Gazebo camera model and the node config values
    python3 -I tools/flight_profile.py --check                compare every place that must agree; exit 1 on a mismatch
    python3 -I tools/flight_profile.py --check-pi             the same for the Pi's own copy of the node (~/node_src, over
                                                              ssh): its two config files and its source; skipped when
                                                              the Pi does not answer. tools/pi_node_sync.sh brings it in step
    python3 -I tools/flight_profile.py --node-args track      key=value settings for the node (hover and turn)
    python3 -I tools/flight_profile.py --node-args follow [--rung r2] [--limits near|far|config] [--figure mpfb]
    python3 -I tools/flight_profile.py --rung-field r2 band_m  one value of a follow rung (for shell scripts)

The follow's limits (turn rate, speeds, braking room, the height from the picture) are two blocks of the profile:
near_limits, the goal's, which --sync writes into the node's config files, and far_limits, what those files held for
9 m. --limits near or far passes one of them to the node; config passes neither, so the config file's own apply
(far is the default, so the baseline rung flies as it did; --near means --limits near).

Other tools import it: flight_profile.camera() gives the pinhole model (fx, centre, tilt); DRONE_CAM=stock in the
environment gives PX4's own mono_cam instead (1280 x 960, 99.7 degrees, level), for scoring logs flown before the sync.

The Gazebo camera: PX4's x500_mono_cam and this repo's qav250 both include model://mono_cam. --sync writes a mono_cam
with the profile's lens and tilt into sim/gazebo/camera_models/, and run_sim.sh puts that folder first on Gazebo's
model path, so both drones get it under the same model and topic names (run_sim.sh --camera stock leaves it out).
"""
import argparse
import json
import math
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PROFILE = REPO / "sim" / "flight_profile.json"
CAMERA_MODELS = REPO / "sim" / "gazebo" / "camera_models"
CAMERA_MODELS_AS_BUILT = REPO / "sim" / "gazebo" / "camera_models_asbuilt"
STOCK = {"name": "PX4 mono_cam (x500_mono_cam)", "hfov_rad": 1.74, "image": [1280, 960], "tilt_down_deg": 0.0, "fx": 539.94}
NODE_CONFIGS = ("node/config/sim.conf", "node/config/bench.conf")


def load():
    return json.loads(PROFILE.read_text(encoding="utf-8"))


def camera(which=None):
    """Pinhole model of the drone camera: width, height, hfov_rad, fx, fy, cx, cy, tilt_down_deg.
    which: "profile" (default), "asbuilt" for the camera as it is mounted on the drone, its picture turned upright
    (problem S15), or "stock" for PX4's mono_cam; the DRONE_CAM environment variable sets the default."""
    which = which or os.environ.get("DRONE_CAM", "profile")
    if which == "stock":
        w, h = STOCK["image"]
        return {"which": "stock", "name": STOCK["name"], "width": w, "height": h, "hfov_rad": STOCK["hfov_rad"], "fx": STOCK["fx"],
                "fy": STOCK["fx"], "cx": w / 2.0, "cy": h / 2.0, "tilt_down_deg": 0.0}
    if which not in ("profile", "asbuilt"):
        raise ValueError(f"DRONE_CAM / camera(): {which!r} is not profile, asbuilt or stock")
    c = load()["camera" if which == "profile" else "camera_as_built"]
    w, h = c["image"]
    hfov = math.radians(c["hfov_deg"])
    fx = (w / 2.0) / math.tan(hfov / 2.0)
    return {"which": which, "name": c["name"], "width": w, "height": h, "hfov_rad": hfov, "fx": fx, "fy": fx, "cx": w / 2.0,
            "cy": h / 2.0, "tilt_down_deg": float(os.environ.get("ASBUILT_TILT") or c["tilt_down_deg"] if which == "asbuilt" else c["tilt_down_deg"]),
            "turn_deg": float(os.environ.get("ASBUILT_YAW") or 0.0) if which == "asbuilt" else 0.0}


def vfov_deg(cam):
    return 2.0 * math.degrees(math.atan((cam["height"] / 2.0) / cam["fy"]))


def rung(name=None):
    f = load()["follow"]
    name = name or f["goal"]
    if name in ("goal", "baseline"):
        name = f[name]
    if name not in f["rungs"]:
        raise SystemExit(f"no follow rung {name!r}; the profile has {', '.join(f['rungs'])}")
    return name, f["rungs"][name]


def limit_text(v):
    return str(v).lower() if isinstance(v, bool) else format(v, "g")


def node_args(mode, rung_name=None, near=False, figure=None, which=None, limits=None):
    """key=value settings for shirt_node, in the order given on its command line.
    limits (follow only): "near", "far" or "config" (none passed); near=True means "near"; the default is "far"."""
    p, cam = load(), camera(which)
    out = [f"camera_fx={cam['fx']:.2f}", f"camera_pitch_deg={-cam['tilt_down_deg']:g}", f"image_width={cam['width']}",
           f"image_height={cam['height']}"]
    if mode == "track":
        h = p["track"]["height_m"]
        out += [f"takeoff_alt_m={h:g}", f"hold_alt_m={h:g}"]
    elif mode == "follow":
        _name, r = rung(rung_name)
        out += [f"takeoff_alt_m={r['height_m']:g}", f"hold_alt_m={r['height_m']:g}", f"follow_standoff_m={r['standoff_m']:g}"]
        limits = limits or ("near" if near else "far")
        if limits not in ("near", "far", "config"):
            raise SystemExit(f"--limits takes near, far or config, not {limits!r}")
        if limits != "config":
            out += [f"{k}={limit_text(v)}" for k, v in p["follow"][limits + "_limits"].items() if k != "about"]
    else:
        raise SystemExit("--node-args takes track or follow")
    if figure == "mpfb":
        out.append(f"person_height_m={p['target']['sim_figure_height_m']:g}")
    return out


def camera_sdf(cam):
    """PX4 v1.18.0's mono_cam with the lens, the picture size and the tilt replaced (the sensor is turned inside the
    camera link: in Gazebo's frame a positive pitch points +x below the horizon)."""
    tilt = math.radians(cam["tilt_down_deg"])
    turn = f"{math.radians(-cam['turn_deg']):.6f}" if cam.get("turn_deg") else "0"      # clockwise off the nose in the settings, counter-clockwise in Gazebo (problem F14)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<!-- Written by tools/flight_profile.py --sync from sim/flight_profile.json; do not edit by hand.
     {cam['name']}: {math.degrees(cam['hfov_rad']):.1f} degrees across, {cam['width']} x {cam['height']}, tilted {cam['tilt_down_deg']:g} degrees down.
     A copy of PX4 v1.18.0's mono_cam with those three values changed; same model, link and sensor names. -->
<sdf version='1.9'>
  <model name='mono_cam'>
    <pose>0 0 0 0 0 0</pose>
    <self_collide>false</self_collide>
    <static>false</static>
    <link name="camera_link">
      <inertial>
        <pose>0.03 0.03 0.03 0 0 0</pose>
        <mass>0.050</mass>
        <inertia><ixx>0.00004</ixx><ixy>0</ixy><ixz>0</ixz><iyy>0.00004</iyy><iyz>0</iyz><izz>0.00004</izz></inertia>
      </inertial>
      <visual name="mono_cam/visual/housing">
        <geometry><box><size>0.02 0.04 0.04</size></box></geometry>
      </visual>
      <visual name="mono_cam/visual/lens">
        <pose>0.015 0 0 0 1.5707 0</pose>
        <geometry><cylinder><radius>0.008</radius><length>0.01</length></cylinder></geometry>
      </visual>
      <sensor name="camera" type="camera">
        <gz_frame_id>camera_link</gz_frame_id>
        <pose>0 0 0 0 {tilt:.6f} {turn}</pose>
        <camera>
          <horizontal_fov>{cam['hfov_rad']:.6f}</horizontal_fov>
          <image><width>{cam['width']}</width><height>{cam['height']}</height></image>
          <clip><near>0.1</near><far>3000</far></clip>
        </camera>
        <always_on>1</always_on>
        <update_rate>30</update_rate>
        <visualize>true</visualize>
      </sensor>
      <gravity>true</gravity>
      <velocity_decay />
    </link>
  </model>
</sdf>
"""


CAMERA_CONFIG = """<?xml version="1.0"?>
<model>
  <name>mono_cam</name>
  <version>1.0</version>
  <sdf version="1.9">model.sdf</sdf>
  <description>The drone camera with the lens and tilt of sim/flight_profile.json (tools/flight_profile.py --sync). Takes the place of PX4's mono_cam.</description>
</model>
"""


def conf_values(rel=NODE_CONFIGS[0]):
    """The node config lines that must match the profile: key -> text of the value. The drone's file (bench.conf) takes the
    camera as it is mounted, with its roll; the simulator's takes the profile's upright one (problem F10, 2026-12-12)."""
    drone = rel.endswith("bench.conf")
    p, cam = load(), camera("asbuilt" if drone else "profile")
    _n, goal = rung("goal")
    out = {"camera_fx": f"{cam['fx']:.2f}", "camera_pitch_deg": f"{-cam['tilt_down_deg']:g}", "image_width": str(cam["width"]),
           "image_height": str(cam["height"]), "takeoff_alt_m": f"{p['track']['height_m']:g}", "hold_alt_m": f"{p['track']['height_m']:g}",
           "follow_standoff_m": f"{goal['standoff_m']:g}"}
    out["camera_roll_deg"] = str(p["camera_as_built"]["roll_deg"]) if drone else "0"
    # the goal's limits go with the goal's distance: the distance alone with the 9 m limits is the case that came within
    # 0.5 m of the person (round R004)
    out.update({k: limit_text(v) for k, v in p["follow"]["near_limits"].items() if k != "about"})
    return out


def same_value(a, b):
    try:
        return abs(float(a) - float(b)) < 0.006
    except ValueError:
        return a.strip().lower() == b.strip().lower()


def conf_read(path):
    got = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*([A-Za-z_0-9]+)\s*=\s*([^#]*)", line)
        if m:
            got[m.group(1)] = m.group(2).strip()
    return got


def sync():
    changed = []
    for folder, cam in ((CAMERA_MODELS, camera("profile")), (CAMERA_MODELS_AS_BUILT, camera("asbuilt"))):
        d = folder / "mono_cam"
        d.mkdir(parents=True, exist_ok=True)
        for name, text in (("model.sdf", camera_sdf(cam)), ("model.config", CAMERA_CONFIG)):
            f = d / name
            if not f.exists() or f.read_text(encoding="utf-8") != text:
                f.write_text(text, encoding="utf-8", newline="\n")
                changed.append(str(f.relative_to(REPO)))
    for rel in NODE_CONFIGS:
        if (os.environ.get("ASBUILT_TILT") or os.environ.get("ASBUILT_YAW")) and rel.endswith("bench.conf"):
            continue        # a trial of another tilt in the simulator never reaches the drone's own file (it did once, 2026-12-16)
        want = conf_values(rel)
        path = REPO / rel
        text = path.read_text(encoding="utf-8")
        new = text
        for key, value in want.items():
            new, n = re.subn(rf"(?m)^(\s*{key}\s*=\s*)([^#\n]*?)(\s*(#.*)?)$", lambda m: m.group(1) + value + m.group(3), new, count=1)
            if n == 0:      # a key the file does not have yet goes under the follow distance
                new, n = re.subn(r"(?m)^(\s*follow_standoff_m\s*=.*)$",
                                 lambda m: m.group(1) + chr(10) + f"{key} = {value}", new, count=1)
            if n == 0:
                raise SystemExit(f"{rel}: no line for {key}")
        if new != text:
            path.write_text(new, encoding="utf-8", newline="\n")
            changed.append(rel)
    print("written: " + (", ".join(changed) if changed else "nothing (already in step)"))


def check():
    p, cam = load(), camera("profile")
    bad, notes, gaps = [], [], []

    def need(ok, what):
        (notes if ok else bad).append(("ok   " if ok else "DIFF ") + what)

    # 1. the Gazebo camera model
    sdf = CAMERA_MODELS / "mono_cam" / "model.sdf"
    need(sdf.exists() and sdf.read_text(encoding="utf-8") == camera_sdf(cam),
         f"Gazebo camera model {sdf.relative_to(REPO)}: {math.degrees(cam['hfov_rad']):.1f} degrees, {cam['width']} x {cam['height']}, tilt {cam['tilt_down_deg']:g} down")
    ab = CAMERA_MODELS_AS_BUILT / "mono_cam" / "model.sdf"
    need(ab.exists() and ab.read_text(encoding="utf-8") == camera_sdf(camera("asbuilt")), f"Gazebo camera model {ab.relative_to(REPO)} (as built)")
    run_sim = (REPO / "sim/gazebo/run_sim.sh").read_text(encoding="utf-8")
    need("camera_models" in run_sim, "sim/gazebo/run_sim.sh puts sim/gazebo/camera_models first on the model path")
    # 2. the node's config files
    for rel in NODE_CONFIGS:
        want = conf_values(rel)
        got = conf_read(REPO / rel)
        for key, value in want.items():
            same = key in got and same_value(got[key], value)
            need(same, f"{rel}: {key} = {got.get(key, 'missing')} (profile: {value})")
    got = conf_read(REPO / "node/config/bench.conf")
    need("person_height_m" in got and same_value(got["person_height_m"], f"{p['target']['height_m']:g}"),
         f"node/config/bench.conf: person_height_m = {got.get('person_height_m', 'missing')} (profile, the wearer: {p['target']['height_m']:g})")
    # 3. the renders' lens
    cm = (REPO / "sim/shirt_render/camera_model.py").read_text(encoding="utf-8")
    m = re.search(r"(?m)^HFOV\s*=\s*\(\s*([0-9.]+)\s*,\s*([0-9.]+)\s*\)", cm)
    mid = (float(m.group(1)) + float(m.group(2))) / 2 if m else None
    need(mid is not None and abs(mid - p["camera"]["hfov_deg"]) < 0.05,
         f"sim/shirt_render/camera_model.py lens: {m.group(1) + '-' + m.group(2) + ' degrees, middle ' + format(mid, 'g') if m else 'not found'} "
         f"(profile: {p['camera']['hfov_deg']})")
    # 4. the stills' viewpoint grid holds every rung (a range of heights and distances is wanted; a rung outside it is a gap)
    sys.path.insert(0, str(REPO / "sim" / "shirt_render"))
    try:
        import viewpoints
        d_lo, d_hi = viewpoints.DISTANCE_M[0][0], viewpoints.DISTANCE_M[-1][1]
        h_lo, h_hi = viewpoints.HEIGHT_M[0][0], viewpoints.HEIGHT_M[-1][1]
        for name, r in p["follow"]["rungs"].items():
            ch = r["height_m"]
            slant = math.hypot(r["standoff_m"], ch)
            inside = d_lo <= slant <= d_hi and h_lo <= ch <= h_hi
            gaps.append(("ok   " if inside else "GAP  ") + f"stills' viewpoint grid ({d_lo:g}-{d_hi:g} m away, {h_lo:g}-{h_hi:g} m up) "
                        f"{'holds' if inside else 'does not hold'} rung {name} ({r['standoff_m']:g} m behind, {ch:g} m up: "
                        f"{slant:.1f} m from the camera)" + ("" if inside else "; problem C13 (wiki/projects/drone/problems/)"))
    except Exception as e:  # noqa: BLE001
        need(False, f"sim/shirt_render/viewpoints.py could not be read: {e}")
    # 5. the video test's default camera place
    vm = (REPO / "sim/shirt_render/video_motion.py").read_text(encoding="utf-8")
    m = re.search(r'spec\.get\("distance_m",\s*([0-9.]+)\),\s*spec\.get\("height_m",\s*([0-9.]+)\)', vm)
    vd = p["renders"]["video_default"]
    need(bool(m) and float(m.group(1)) == vd["distance_m"] and float(m.group(2)) == vd["height_m"],
         f"sim/shirt_render/video_motion.py default camera place: {m.group(1) + ' m away, ' + m.group(2) + ' m up' if m else 'not found'} "
         f"(profile: {vd['distance_m']:g} m, {vd['height_m']:g} m)")
    for line in notes + gaps + bad:
        print(line)
    n_gap = sum(g.startswith("GAP") for g in gaps)
    print((f"{len(bad)} mismatch(es)" if bad else "all in step")
          + (f"; {n_gap} gap(s) in what the stills cover (not a mismatch: they wait for a data version)" if n_gap else ""))
    return 1 if bad else 0


PI = ("drone@192.168.50.2", "~/.ssh/drone_pi", "node_src")


def pi_run(command):
    """Run a command on the Pi; None when it does not answer."""
    import subprocess
    host, key, _src = PI
    try:
        r = subprocess.run(["ssh", "-i", os.path.expanduser(key), "-o", "BatchMode=yes", "-o", "ConnectTimeout=6", host, command],
                           capture_output=True, text=True, timeout=40)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout if r.returncode == 0 else None


def source_digest(files):
    """One digest of the node's source and config files, line endings left out: [(relative name, bytes)] -> hex."""
    import hashlib
    h = hashlib.md5()
    for name, data in sorted(files):
        h.update(name.encode() + b"=" + hashlib.md5(data.replace(bytes([13]), b"")).hexdigest().encode() + b";")
    return h.hexdigest()


def node_files_here():
    out = []
    for sub in ("src", "config"):
        for f in sorted((REPO / "node" / sub).rglob("*")):
            if f.is_file() and f.suffix in (".cpp", ".hpp", ".conf"):
                out.append((f.relative_to(REPO / "node").as_posix(), f.read_bytes()))
    return out


def check_pi():
    """The Pi's own copy of the node: the config values the profile sets, and the whole source against this repo's."""
    src = PI[2]
    if pi_run("true") is None:
        print("skipped: the Pi does not answer on " + PI[0])
        return 0
    bad = []
    for rel in NODE_CONFIGS:
        want = conf_values(rel)
        text = pi_run(f"cat {src}/{rel}")
        if text is None:
            bad.append(f"DIFF the Pi has no {src}/{rel}")
            continue
        got = {}
        for line in text.splitlines():
            m = re.match(r"\s*([A-Za-z_0-9]+)\s*=\s*([^#]*)", line)
            if m:
                got[m.group(1)] = m.group(2).strip()
        wrong = [f"{k} = {got.get(k, 'missing')} (profile: {v})" for k, v in want.items() if k not in got or not same_value(got[k], v)]
        print(("ok   " if not wrong else "DIFF ") + f"the Pi's {rel}: " + ("the profile's values" if not wrong else "; ".join(wrong)))
        bad += wrong
    listing = pi_run(f"cd {src}/node && for f in $(find src config -type f | sort); do case $f in *.cpp|*.hpp|*.conf) "
                     "printf '%s=%s;' \"$f\" \"$(tr -d '\r' < $f | md5sum | cut -c1-32)\";; esac; done")
    import hashlib
    here = "".join(f"{n}={hashlib.md5(d.replace(bytes([13]), b'')).hexdigest()};" for n, d in node_files_here())
    if listing is None:
        bad.append("the Pi's source could not be read")
        print("DIFF the Pi's node source could not be read")
    else:
        a = dict(x.split("=") for x in listing.strip(";").split(";") if "=" in x)
        b = dict(x.split("=") for x in here.strip(";").split(";") if "=" in x)
        differ = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
        print(("ok   " if not differ else "DIFF ") + f"the Pi's node source and configs ({len(a)} files): "
              + ("the same as this repo's" if not differ else f"{len(differ)} differ: " + ", ".join(differ[:8])))
        bad += differ
    print("the Pi is in step" if not bad else f"{len(bad)} difference(s) on the Pi: bash tools/pi_node_sync.sh copies the node there and builds it")
    return 1 if bad else 0


def show():
    p, cam = load(), camera("profile")
    v = vfov_deg(cam)
    tilt = cam["tilt_down_deg"]
    print(f"camera: {cam['name']}")
    print(f"  {math.degrees(cam['hfov_rad']):.1f} x {v:.1f} degrees, {cam['width']} x {cam['height']} px, fx = fy = {cam['fx']:.2f} px, tilted {tilt:g} degrees down")
    print(f"  sees from {tilt - v / 2:+.1f} to {tilt + v / 2:+.1f} degrees below the horizon with the drone level")
    print(f"  (PX4's mono_cam: {math.degrees(STOCK['hfov_rad']):.1f} degrees, fx {STOCK['fx']}: a person is {cam['fx'] / STOCK['fx']:.2f} times larger in the profile camera)")
    hgt = p["target"]["sim_figure_height_m"]
    print(f"wearer's height {p['target']['height_m']:g} m; Gazebo figure {hgt:g} m (used below); "
          f"hover-and-turn height {p['track']['height_m']:g} m")
    print("follow rungs (camera taken at the flight height; a drone model adds its own camera offset):")
    print("rung | behind m | up m | head / feet below horizon | person px tall | feet in picture, level | with 10 deg nose up")
    for name, r in p["follow"]["rungs"].items():
        d, h = r["standoff_m"], r["height_m"]
        head, feet = math.degrees(math.atan2(h - hgt, d)), math.degrees(math.atan2(h, d))
        px = cam["fy"] * (math.tan(math.radians(feet - tilt)) - math.tan(math.radians(head - tilt)))
        lo, hi = tilt - v / 2, tilt + v / 2
        tag = " (goal)" if name == p["follow"]["goal"] else " (baseline)" if name == p["follow"]["baseline"] else ""
        print(f"{name}{tag} | {d:g} | {h:g} | {head:.1f} / {feet:.1f} | {px:.0f} | {'yes' if lo < head and feet < hi else 'NO'} | "
              f"{'yes' if feet < hi - 10 else 'no'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--show", action="store_true")
    ap.add_argument("--sync", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--check-pi", action="store_true", help="compare the Pi's own copy of the node over ssh")
    ap.add_argument("--node-args", metavar="MODE")
    ap.add_argument("--rung", default=None)
    ap.add_argument("--near", action="store_true", help="the same as --limits near")
    ap.add_argument("--limits", default=None, choices=("near", "far", "config"),
                    help="follow: which limits to pass (default far; config passes none, so the config file's own apply)")
    ap.add_argument("--figure", default=None)
    ap.add_argument("--camera", default=None, choices=("profile", "stock"))
    ap.add_argument("--rung-field", nargs=2, metavar=("RUNG", "FIELD"))
    ap.add_argument("--rungs", action="store_true", help="print the rung names, far to near")
    a = ap.parse_args()
    if a.sync:
        sync()
    if a.show:
        show()
    if a.node_args:
        print(" ".join(node_args(a.node_args, a.rung, a.near, a.figure, a.camera, a.limits)))
    if a.rung_field:
        _n, r = rung(a.rung_field[0])
        v = r[a.rung_field[1]]
        print(" ".join(f"{x:g}" for x in v) if isinstance(v, list) else f"{v:g}" if isinstance(v, (int, float)) else v)
    if a.rungs:
        print(" ".join(load()["follow"]["rungs"]))
    if a.check_pi:
        code = check_pi()
        if not a.check:
            sys.exit(code)
    if a.check:
        sys.exit(check())


if __name__ == "__main__":
    main()
