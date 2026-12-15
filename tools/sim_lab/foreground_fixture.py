"""Add the exported alternate-print actor without changing the target path."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[2]
PRINT = ROOT / "sim/gazebo/models/actor_mpfb_print/meshes"
FOREGROUND_DISTANCE = 2.7
LATERAL_SCALE = -0.60


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clear", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    scene = ET.parse(args.clear)
    world = scene.getroot().find("world")
    (target,) = world.findall("actor")
    if target.get("name") != "target_blue":
        parser.error("use the clear control with target_blue")
    foreground = deepcopy(target)
    foreground.set("name", "foreground_print")
    for filename in foreground.findall(".//filename"):
        filename.text = filename.text.replace("model://actor_shirt/", "model://actor_mpfb_print/")
    for pose in foreground.findall(".//waypoint/pose"):
        _, y, z, roll, pitch, yaw = map(float, pose.text.split())
        pose.text = f"{FOREGROUND_DISTANCE:g} {y * LATERAL_SCALE:.4f} {z:g} {roll:g} {pitch:g} {-yaw:.4f}"
    world.set("name", "shirt_visibility_foreground")
    world.append(foreground)
    ET.indent(scene, space="  ")
    args.output.mkdir()
    output = args.output / "shirt_visibility_foreground.sdf"
    scene.write(output, encoding="utf-8", xml_declaration=True)
    sources = [args.clear, *sorted(PRINT.iterdir()), output]
    manifest = dict(foreground_distance_m=FOREGROUND_DISTANCE, lateral_scale=LATERAL_SCALE,
                    sha256={str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in sources})
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
