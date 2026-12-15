"""Validate and fingerprint an isolated Gazebo follow scenario."""
import hashlib
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GAZEBO = ROOT / "sim/gazebo"
PROFILE = ROOT / "sim/flight_profile.json"
NAME = re.compile(r"[a-z][a-z0-9_]{0,63}\Z")
SCENARIO_KEYS = {
    "schema_version", "case", "seed", "units", "frame", "world", "vehicle", "camera",
    "actor", "rung", "tracking_seconds", "sensor_perturbations", "expected_events",
}


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def project_assets(scene):
    world = GAZEBO / "worlds" / (scene["world"] + ".sdf")
    xml = ET.parse(world).getroot().find("world")
    if xml is None or xml.get("name") != scene["world"]:
        raise ValueError("world name differs from the SDF")
    if not any(actor.get("name") == scene["actor"] for actor in xml.iter("actor")):
        raise ValueError("actor not in the world")
    if scene["actor"] != "target_blue":
        raise ValueError("the follow scorer requires the target_blue actor")
    paths = {world}
    visited = set()

    def add_model(name):
        if name in visited:
            return
        visited.add(name)
        directory = GAZEBO / "models" / name
        if not directory.is_dir():
            raise ValueError(f"missing local Gazebo model: {name}")
        for path in sorted(directory.rglob("*")):
            if path.is_file() and path.suffix != ".blend":
                paths.add(path)
                if path.suffix == ".sdf":
                    add_references(ET.parse(path).getroot())

    def add_references(tree):
        for element in tree.iter():
            value = (element.text or "").strip()
            if not value.startswith("model://"):
                continue
            relative = Path(value.removeprefix("model://"))
            if relative.is_absolute() or not relative.parts or ".." in relative.parts:
                raise ValueError(f"invalid model URI: {value}")
            if not (GAZEBO / "models" / relative).exists():
                raise ValueError(f"missing model asset: {value}")
            add_model(relative.parts[0])

    add_references(xml)
    camera = GAZEBO / ("camera_models_asbuilt" if scene["camera"] == "asbuilt" else "camera_models")
    paths.update((camera / "mono_cam").glob("model.*"))
    paths.update(ROOT / name for name in (
        "sim/flight_profile.json", "sim/gazebo/params/sitl.params", "sim/gazebo/params/x500.params",
        "sim/gazebo/run_sim.sh", "sim/gazebo/mesa_env.sh", "node/config/sim.conf",
        "node/tests/follow_test.sh", "tools/flight_profile.py", "tools/truth_bridge.py",
        "tools/flight_log.py", "tools/score_follow.py", "tools/actor_truth.py",
        "tools/audit/sim_run_report.py", "tools/audit/course_score.py", "tools/audit/camera_metrics.py",
        "tools/audit/follow_place_score.py", "tools/sim_lab/scenario.py", "tools/sim_lab/run.py",
        "tools/sim_lab/score.py",
    ))
    return {path.relative_to(ROOT).as_posix(): sha256(path) for path in sorted(paths)}


def load(path):
    scene = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(scene, dict) or set(scene) != SCENARIO_KEYS or scene["schema_version"] != 1:
        raise ValueError("expected version 1 scenario fields")
    for key in ("case", "world", "actor", "rung"):
        if not isinstance(scene[key], str) or not NAME.fullmatch(scene[key]):
            raise ValueError(f"invalid {key}")
    if scene["units"] != "SI" or scene["frame"] != "gazebo_world":
        raise ValueError("expected SI units in the Gazebo world frame")
    if scene["vehicle"] != "gz_x500_mono_cam" or scene["camera"] not in ("profile", "asbuilt"):
        raise ValueError("unsupported vehicle or camera")
    if scene["sensor_perturbations"] != "baseline":
        raise ValueError("this runner implements baseline sensors")
    if type(scene["seed"]) is not int or not 0 <= scene["seed"] < 2**31:
        raise ValueError("seed must be a nonnegative 31-bit integer")
    if type(scene["tracking_seconds"]) is not int or not 10 <= scene["tracking_seconds"] <= 600:
        raise ValueError("tracking_seconds must be an integer from 10 to 600")
    if scene["expected_events"] != ["px4_ready", "follow_test_finished"]:
        raise ValueError("expected the two baseline lifecycle events")
    profile = json.loads(PROFILE.read_text(encoding="utf-8"))
    if scene["rung"] not in profile["follow"]["rungs"]:
        raise ValueError("unknown flight profile rung")
    return scene, project_assets(scene)
