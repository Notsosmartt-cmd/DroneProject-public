"""Build matched fixed-camera visibility worlds and validate their geometry offline."""
import argparse
from collections import Counter
import csv
import hashlib
from itertools import groupby
import json
import math
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools")]
from actor_truth import body_cover, figure_sizes, load_actors, load_boxes, segment_hits_box
from loss_projection import torso_position

BASE = ROOT / "sim/gazebo/worlds/shirt_course_cross.sdf"
PROFILE = ROOT / "sim/flight_profile.json"
ACTOR = "target_blue"
CAMERA_POSITION = (0.0, 0.0, 2.242)
SECONDS = 36
SAMPLE_HZ = 30
CASES = {
    "clear": None,
    "rail": ((2.5, 0.0, 1.72), (0.12, 1.0, 0.13)),
    "post": ((2.5, 0.0, 1.2), (0.18, 0.55, 2.4)),
    "absent": None,
}


def insert_box(world, center, size):
    model = ET.SubElement(world, "model", name="fixture_occluder")
    ET.SubElement(model, "static").text = "true"
    ET.SubElement(model, "pose").text = " ".join(map(str, (*center, 0, 0, 0)))
    link = ET.SubElement(model, "link", name="body")
    dimensions = " ".join(map(str, size))
    for kind in ("collision", "visual"):
        node = ET.SubElement(link, kind, name=kind)
        geometry = ET.SubElement(node, "geometry")
        ET.SubElement(ET.SubElement(geometry, "box"), "size").text = dimensions
    visual = link.find("visual")
    ET.SubElement(ET.SubElement(visual, "material"), "diffuse").text = "0.42 0.39 0.35 1"


def make_world(case, path):
    tree = ET.parse(BASE)
    world = tree.getroot().find("world")
    actors = world.findall("actor")
    if [actor.get("name") for actor in actors] != [ACTOR]:
        raise ValueError("base course must contain only the target actor")
    world.set("name", path.stem)
    if case == "absent":
        world.remove(actors[0])
    if CASES[case] is not None:
        insert_box(world, *CASES[case])
    ET.indent(tree, space="  ")
    with path.open("xb") as stream:
        tree.write(stream, encoding="utf-8", xml_declaration=True)


def expected_samples(path, camera, height, width):
    actor = load_actors(path).get(ACTOR)
    boxes = load_boxes(path)
    tripod = (*CAMERA_POSITION, 1.0, 0.0, 0.0, 0.0)
    for frame in range(SECONDS * SAMPLE_HZ + 1):
        t = frame / SAMPLE_HZ
        if actor is None:
            yield dict(time_s=t, projection="target-absent", body_cover=None, torso_blocked=None)
            continue
        figure = actor.pose_at(t)
        x, y, z, _ = figure
        ground = z - 1.0
        state = torso_position(tripod, figure, camera, (0.0, 0.0, 0.0))
        cover = body_cover(CAMERA_POSITION, x, y, ground, (), boxes, height=height, width=width)
        blocked = any(segment_hits_box(CAMERA_POSITION, (x, y, ground + 1.2), center, size)
                      for _, center, size in boxes)
        yield dict(time_s=t, projection=state, body_cover=cover, torso_blocked=blocked)


def visibility(row):
    if row["projection"] != "torso-in-frame":
        return row["projection"]
    if row["body_cover"] == 1:
        return "full-body-proxy"
    if row["body_cover"] > 0:
        return "partial-body-proxy"
    return "clear-body-proxy"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    profile = json.loads(PROFILE.read_text(encoding="utf-8"))
    camera = profile["camera_as_built"]
    height, width = figure_sizes(BASE)[ACTOR]
    output = args.output
    output.mkdir()
    report = dict(source=str(BASE.relative_to(ROOT)), source_sha256=hashlib.sha256(BASE.read_bytes()).hexdigest(),
                  figure_view_pose=[*CAMERA_POSITION, 0, math.radians(camera["tilt_down_deg"]), 0],
                  camera=camera, actor_height_m=height, actor_width_m=width,
                  sample_hz=SAMPLE_HZ, seconds=SECONDS, cases={})
    clear_projection = None
    for case in CASES:
        path = output / f"shirt_visibility_{case}.sdf"
        make_world(case, path)
        rows = list(expected_samples(path, camera, height, width))
        projection = [row["projection"] for row in rows]
        if case == "clear":
            clear_projection = projection
        elif case != "absent" and projection != clear_projection:
            raise ValueError(f"{case}: occluder variant changed the target path or camera projection")
        states = [visibility(row) for row in rows]
        counts = Counter(states)
        spans = []
        start = 0
        for state, group in groupby(states):
            count = sum(1 for _ in group)
            spans.append(dict(state=state, first_s=start / SAMPLE_HZ, samples=count))
            start += count
        with (output / f"{case}_truth.csv").open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        placement = CASES[case]
        box = dict(center_m=placement[0], size_m=placement[1]) if placement else None
        report["cases"][case] = dict(world=path.name, sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                                     occluder=box, samples=len(rows), expected=dict(counts), spans=spans)
    checks = {
        "clear": ("clear-body-proxy",),
        "rail": ("clear-body-proxy", "partial-body-proxy"),
        "post": ("clear-body-proxy", "partial-body-proxy", "full-body-proxy"),
        "absent": ("target-absent",),
    }
    for case, required in checks.items():
        observed = report["cases"][case]["expected"]
        if any(not observed.get(key) for key in required):
            raise ValueError(f"{case}: expected geometry states missing: {observed}")
        if case != "post" and observed.get("full-body-proxy"):
            raise ValueError(f"{case}: unexpected fully covered body")
        if case == "clear" and observed.get("partial-body-proxy"):
            raise ValueError(f"{case}: unexpected partial body cover")
        if case == "absent" and observed != {"target-absent": SECONDS * SAMPLE_HZ + 1}:
            raise ValueError(f"absent fixture contains actor samples: {observed}")
    for case, cover in (("rail", "partial-body-proxy"), ("post", "full-body-proxy")):
        states = [span["state"] for span in report["cases"][case]["spans"]]
        in_view_spans = (list(chunk) for in_view, chunk in groupby(states, key=lambda state: state.endswith("-proxy"))
                         if in_view)
        if not any(group[0] == group[-1] == "clear-body-proxy" and cover in group
                   for group in in_view_spans):
            raise ValueError(f"{case} has no clear to occluded to clear pass inside view: {states}")
    (output / "manifest.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report["cases"], indent=2))


if __name__ == "__main__":
    main()
