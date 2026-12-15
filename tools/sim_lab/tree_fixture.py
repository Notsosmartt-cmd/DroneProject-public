"""Insert the project's exported pine into the fixed-camera clear control."""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET


ROOT = Path(__file__).resolve().parents[2]
PINE = ROOT / "sim/gazebo/models/tree_pine"
POSE = "2.5 0 0 0 0 0"
SCALE = "0.55 0.55 0.55"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clear", type=Path, help="clear fixture world")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    scene = ET.parse(args.clear)
    world = scene.getroot().find("world")
    tree = ET.parse(PINE / "model.sdf").getroot().find("model")
    tree.set("name", "fixture_tree")
    ET.SubElement(tree, "pose").text = POSE
    mesh = tree.find("link/visual/geometry/mesh")
    ET.SubElement(mesh, "scale").text = SCALE
    # The pilot tests optical occlusion in a fixed camera. It has no flight collisions.
    link = tree.find("link")
    for collision in link.findall("collision"):
        link.remove(collision)
    world.set("name", "shirt_visibility_tree")
    world.append(tree)
    ET.indent(scene, space="  ")
    args.output.mkdir()
    output = args.output / "shirt_visibility_tree.sdf"
    scene.write(output, encoding="utf-8", xml_declaration=True)
    sources = [args.clear, PINE / "model.sdf", PINE / "meshes/tree_pine.obj", PINE / "meshes/tree_pine.png", output]
    manifest = dict(pose=POSE, scale=SCALE, sha256={str(path): hashlib.sha256(path.read_bytes()).hexdigest()
                                                    for path in sources})
    (args.output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
