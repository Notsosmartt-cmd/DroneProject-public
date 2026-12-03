"""Render random scenes of several walking people from drone viewpoints, with labels.

    blender --background --python walk_scene.py -- --stills 80 --frames 72 --seed 1

Writes dataset/raw/*.png and dataset/meta.json. Run make_dataset.py afterwards.
"""
import argparse
import json
import math
import random
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from people import Person, linear, material  # noqa: E402

args = argparse.ArgumentParser()
args.add_argument("--stills", type=int, default=80)
args.add_argument("--frames", type=int, default=72)
args.add_argument("--seed", type=int, default=1)
args.add_argument("--out", default="dataset", help="output folder, next to this script")
args.add_argument("--samples", type=int, default=32)
args.add_argument("--denoise", choices=["cpu", "gpu", "off"], default="gpu")
args.add_argument("--compression", type=int, default=15, help="PNG compression 0-100")
args.add_argument("--device", choices=["OPTIX", "HIP"], default="OPTIX", help="OPTIX = NVIDIA card, HIP = AMD card")
args.add_argument("--save-blend", action="store_true", help="keyframe the walking sequence and save a .blend to open and play")
args = args.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
random.seed(args.seed)

DATA = HERE / args.out
RAW = DATA / "raw"
RAW.mkdir(parents=True, exist_ok=True)
for old in RAW.glob("*.png"):
    old.unlink()
W, H = 1280, 720

bpy.ops.wm.read_homefile(use_empty=True)
scene = bpy.context.scene

# Bodies are not tied to clothes: any long-sleeve body can wear the shirt or a lookalike in a scene,
# and every top is cut from the same cloth, so that only print and colour tell the target apart.
BLUE = (14, 45, 112)
BODIES = {   # name: height, gender, sleeves
    "p1": (1.78, 1.0, "long"), "p2": (1.69, 1.0, "long"), "p3": (1.67, 0.0, "long"), "p4": (1.81, 1.0, "long"),
    "p5": (1.72, 1.0, "long"), "p6": (1.66, 0.0, "long"), "p7": (1.70, 0.0, "long"), "p8": (1.76, 1.0, "long"),
    "s1": (1.74, 1.0, "short"), "s2": (1.84, 1.0, "short"), "s3": (1.68, 0.0, "short"),
}
SKIN = [(222, 182, 160), (214, 170, 146), (196, 150, 124), (188, 140, 112), (150, 108, 84), (150, 104, 82), (128, 88, 66), (104, 70, 52), (84, 56, 42)]
HAIR = [(22, 17, 14), (32, 23, 18), (46, 30, 22), (74, 52, 34), (112, 76, 44), (150, 118, 76), (96, 94, 92)]
LEGS = [(60, 66, 78), (30, 32, 38), (46, 48, 54), (72, 92, 128), (58, 76, 112), (40, 58, 92), (140, 128, 104), (160, 158, 154), (24, 24, 26), (92, 96, 70)]
SHOES = [(35, 36, 40), (210, 208, 204), (60, 46, 36), (225, 224, 220), (30, 30, 34), (120, 40, 36)]
TOPS = [(24, 24, 26), (128, 130, 134), (150, 34, 36), (206, 205, 200), (40, 84, 52), (196, 150, 40), (110, 70, 130), (170, 110, 80), (80, 82, 86)]


def jitter(rgb, amount):
    scale = random.uniform(1 - amount, 1 + amount)
    return tuple(int(min(255, max(0, c * scale + random.uniform(-6, 6)))) for c in rgb)


def shade():
    return random.uniform(0.85, 1.4), random.uniform(0.78, 1.05), random.uniform(0.492, 0.508)


def restyle(person, role):
    colours = {"skin": random.choice(SKIN), "hair": random.choice(HAIR), "legs": random.choice(LEGS), "shoes": random.choice(SHOES)}
    if role in ("target", "blue_long_exact"):
        person.restyle(role, shirt=shade(), **colours)
        return
    if role == "blue_long":
        top = jitter(random.choice([BLUE, (26, 62, 128), (46, 78, 140), (12, 36, 96)]), 0.15)
    elif role == "blue_short":
        top = jitter(random.choice([BLUE, (28, 70, 150), (60, 110, 180)]), 0.15)
    elif role == "navy_long":
        top = jitter((24, 31, 56), 0.2)
    else:
        top = jitter(random.choice(TOPS), 0.12)
    person.restyle(role, top=top, grain=random.uniform(0.0, 1.0), **colours)


def cast_scene():
    """Pick bodies for this scene and what each of them wears."""
    long_bodies = [n for n, b in BODIES.items() if b[2] == "long"]
    roles = {n: "target" for n in random.sample(long_bodies, random.choices([0, 1, 2], [0.08, 0.67, 0.25])[0])}
    if random.random() < 0.55:                       # the hardest lookalike: same cloth, no print
        roles[random.choice([n for n in long_bodies if n not in roles])] = "blue_long_exact"
    for name in random.sample([n for n in BODIES if n not in roles], random.randint(1, 3)):
        if BODIES[name][2] == "short":
            roles[name] = "blue_short" if random.random() < 0.35 else "color"
        else:
            roles[name] = random.choices(["blue_long_exact", "blue_long", "navy_long", "color"], [0.15, 0.2, 0.15, 0.5])[0]
    return roles


start = time.time()
people = {}
for name, (height, gender, sleeves) in BODIES.items():
    people[name] = Person(name, {"height": height, "gender": gender, "top": (128, 130, 134), "sleeves": sleeves,
                                 "skin": SKIN[4], "hair": HAIR[1], "legs": LEGS[0], "shoes": SHOES[0]})
    print("BUILT", name, flush=True)
print("BUILD SECONDS", round(time.time() - start, 1))

# ---------- ground, props, light, camera ----------
bpy.ops.mesh.primitive_plane_add(size=400)
ground = bpy.context.object
gmat = material("ground", (100, 110, 70))
ground.data.materials.append(gmat)
nodes, links = gmat.node_tree.nodes, gmat.node_tree.links
geo, big, ramp_node = nodes.new("ShaderNodeNewGeometry"), nodes.new("ShaderNodeTexNoise"), nodes.new("ShaderNodeValToRGB")
big.inputs["Detail"].default_value = 12.0
big.inputs["Roughness"].default_value = 0.75
links.new(geo.outputs["Position"], big.inputs["Vector"])
links.new(big.outputs["Fac"], ramp_node.inputs["Fac"])
links.new(ramp_node.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
ramp_node.color_ramp.elements[0].position, ramp_node.color_ramp.elements[1].position = 0.36, 0.68
GROUNDS = {   # dark colour, light colour, noise scale
    "grass": ((46, 66, 26), (130, 142, 78), 7.0), "dry_grass": ((104, 96, 56), (178, 166, 112), 6.0),
    "pavement": ((92, 92, 94), (140, 139, 136), 22.0), "asphalt": ((46, 47, 50), (82, 82, 84), 30.0),
    "dirt": ((96, 74, 52), (158, 128, 94), 5.0), "sand": ((178, 156, 118), (214, 196, 156), 9.0),
}

PROP_COLOURS = [(22, 60, 135), (30, 90, 170), (60, 62, 66), (150, 60, 40), (190, 188, 180), (40, 80, 45), (120, 90, 60)]
props = []
for i in range(9):
    if i % 2:
        bpy.ops.mesh.primitive_cylinder_add(radius=0.5, depth=1, vertices=24)
    else:
        bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.data.materials.append(material(f"prop{i}", PROP_COLOURS[i % len(PROP_COLOURS)], rough=0.7))
    o["prop_colour"] = i
    props.append(o)
trees = []
leaf = material("leaf", (52, 78, 34), rough=1.0, weave=1.0)
bark = material("bark", (78, 58, 40), rough=1.0)
for i in range(14):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.16, depth=2.4)
    trunk = bpy.context.object
    trunk.data.materials.append(bark)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1.5)
    crown = bpy.context.object
    for v in crown.data.vertices:
        v.co *= 1 + random.uniform(-0.22, 0.22)
    crown.data.materials.append(leaf)
    trees.append((trunk, crown))
bpy.ops.mesh.primitive_cube_add(size=1)
wall = bpy.context.object
wall_mat = material("wall", (150, 110, 90), rough=0.95)
wall.data.materials.append(wall_mat)

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
scene.collection.objects.link(sun)
scene.world = bpy.data.worlds.new("sky")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes["Background"]
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.angle = math.radians(66)
scene.collection.objects.link(cam)
scene.camera = cam

scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = args.device
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == args.device
scene.cycles.device = "GPU"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = args.denoise != "off"
scene.cycles.denoising_use_gpu = args.denoise == "gpu"
scene.render.image_settings.compression = args.compression
print("DEVICES", [(d.name, d.type) for d in prefs.devices if d.use], flush=True)
scene.render.use_persistent_data = True
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = W, H


def random_setting():
    kind = random.choice(list(GROUNDS))
    dark, light, scale = GROUNDS[kind]
    ramp_node.color_ramp.elements[0].color = (*linear(dark), 1)
    ramp_node.color_ramp.elements[1].color = (*linear(light), 1)
    big.inputs["Scale"].default_value = scale * random.uniform(0.7, 1.4)
    weather = random.choices(["sun", "low_sun", "overcast"], [0.5, 0.2, 0.3])[0]
    azimuth = random.uniform(-180, 180)            # beyond +-90 the sun is behind the people
    if weather == "sun":
        sun.data.energy, sun.data.color = random.uniform(2.8, 4.2), (1.0, 0.96, 0.9)
        elevation, colour, strength = random.uniform(35, 70), (0.45, 0.65, 1.0), random.uniform(0.45, 0.75)
    elif weather == "low_sun":
        sun.data.energy, sun.data.color = random.uniform(2.6, 3.8), (1.0, 0.76, 0.52)
        elevation, colour, strength = random.uniform(10, 25), (0.55, 0.62, 0.85), random.uniform(0.35, 0.6)
    else:
        sun.data.energy, sun.data.color = random.uniform(0.2, 0.7), (1.0, 1.0, 1.0)
        elevation, colour, strength = random.uniform(40, 75), (0.75, 0.78, 0.83), random.uniform(0.9, 1.4)
    sun.rotation_euler = Euler((math.radians(90 - elevation), 0, math.radians(azimuth)))
    sun.data.angle = math.radians(0.6 if weather != "overcast" else 25)
    sky.inputs["Color"].default_value = (*colour, 1)
    sky.inputs["Strength"].default_value = strength
    wall_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (
        *linear(random.choice([(150, 110, 90), (190, 184, 170), (96, 100, 108), (70, 90, 120)])), 1)
    return kind, weather


def scatter_background(focus_y):
    for o in props:
        if random.random() < 0.45:
            sx, sy, sz = random.uniform(0.3, 1.1), random.uniform(0.3, 1.0), random.uniform(0.25, 1.2)
            o.scale = (sx, sy, sz)
            o.location = (random.choice([-1, 1]) * random.uniform(1.6, 8), focus_y + random.uniform(-1, 9), sz / 2)
            o.rotation_euler = (0, 0, random.uniform(0, math.pi))
            o.hide_render = o.hide_viewport = False
        else:
            o.hide_render = o.hide_viewport = True
    wooded = random.random() < 0.5
    for trunk, crown in trees:
        x, y = random.uniform(-30, 30), focus_y + random.uniform(11, 40)
        trunk.location, crown.location = (x, y, 1.2), (x, y, 3.2)
        trunk.hide_render = crown.hide_render = trunk.hide_viewport = crown.hide_viewport = not wooded
    walled = not wooded and random.random() < 0.6
    wall.scale = (random.uniform(8, 30), 0.4, random.uniform(2, 5))
    wall.location = (random.uniform(-6, 6), focus_y + random.uniform(10, 18), wall.scale[2] / 2)
    wall.hide_render = wall.hide_viewport = not walled


def aim(position, target):
    cam.location = Vector(position)
    cam.rotation_euler = (Vector(target) - cam.location).to_track_quat("-Z", "Y").to_euler()


def label(visible):
    """Box, share of the person not hidden by something else, and identity, for each shown person."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    found = []
    for name in visible:
        person = people[name]
        points, probes = [], []
        for obj in (person.top, person.under):
            ev = obj.evaluated_get(dg)
            co = np.empty(len(ev.data.vertices) * 3)
            ev.data.vertices.foreach_get("co", co)
            m = np.array(ev.matrix_world)
            world = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
            points.append(world)
            probes.extend(world[random.sample(range(len(world)), 45)])
        pts = np.vstack(points)
        uvw = np.array([world_to_camera_view(scene, cam, Vector(p)) for p in pts[::4]])
        if (uvw[:, 2] <= 0).any():
            continue
        xs, ys = uvw[:, 0] * W, (1 - uvw[:, 1]) * H
        full = [xs.min(), ys.min(), xs.max(), ys.max()]
        box = [max(0, full[0]), max(0, full[1]), min(W, full[2]), min(H, full[3])]
        if box[2] - box[0] < 3 or box[3] - box[1] < 6:
            continue
        inside = ((box[2] - box[0]) * (box[3] - box[1])) / ((full[2] - full[0]) * (full[3] - full[1]))
        seen = 0
        for p in probes:
            d = Vector(p) - cam.location
            hit, _, _, _, obj, _ = scene.ray_cast(dg, cam.location, d.normalized(), distance=d.length + 0.3)
            seen += bool(hit and obj.original.get("person") == name)
        # a ray that first meets this same person (front or back surface) is not blocked by anything else
        share = seen / len(probes) * inside
        found.append({"person": person.role, "body": name, "target": person.is_target, "box": [round(float(b), 1) for b in box],
                      "visible": round(float(share), 2), "distance_m": round(float((Vector(person.rig.location) - cam.location).length), 2)})
    return found


def render(name):
    scene.render.filepath = str(RAW / f"{name}.png")
    bpy.ops.render.render(write_still=True)


meta = []


def save():
    (DATA / "meta.json").write_text(json.dumps({"width": W, "height": H, "fps": 12, "seed": args.seed, "images": meta}, indent=1))
for i in range(args.stills):
    kind, weather = random_setting()
    distance, height = random.uniform(3.5, 14), random.uniform(2.5, 6.0)
    focus = Vector((0, 0, 1.0))
    scatter_background(0)
    roles = cast_scene()
    shown = list(roles)
    spots = []
    t_pose = time.time()
    for name, person in people.items():
        person.show(name in shown)
    for name in shown:
        restyle(people[name], roles[name])
        for _ in range(60):
            spot = (random.uniform(-0.5, 0.5) * distance, random.uniform(-0.25, 0.45) * distance)
            if all(math.dist(spot, other) > 0.7 for other in spots):
                break
        spots.append(spot)
        view = random.choices(["back", "side", "front"], [0.5, 0.3, 0.2])[0]
        heading = {"back": 180, "side": random.choice([90, -90]), "front": 0}[view] + random.uniform(-40, 40)
        people[name].walk(random.random(), random.uniform(0.0, 1.0) if random.random() < 0.15 else random.uniform(0.75, 1.1))
        people[name].stand_on_ground(spot, heading)
    aim((random.uniform(-0.8, 0.8), -distance, height),
        (focus.x + random.uniform(-0.12, 0.12) * distance, random.uniform(-0.5, 0.5), random.uniform(0.7, 1.2)))
    t_label = time.time()
    labels = label(shown)
    stem = f"still_{i:04d}"
    t = time.time()
    render(stem)
    meta.append({"file": stem, "kind": "still", "ground": kind, "light": weather, "camera_height_m": round(height, 2),
                 "people": labels, "seconds": round(time.time() - t, 2), "label_seconds": round(t - t_label, 2),
                 "pose_seconds": round(t_label - t_pose, 2)})
    print("STILL", i, len(labels), meta[-1]["seconds"], flush=True)
    if i % 100 == 99:
        save()

# ---------- one walking sequence: the target walks past, a blue lookalike crosses in front ----------
random.seed(args.seed + 1000)
for name, role in (("p1", "target"), ("p4", "blue_long_exact"), ("s2", "color")):
    restyle(people[name], role)
kind, weather = random_setting()
scatter_background(2)
cast = ["p1", "p4", "s2"]
for name, person in people.items():
    person.show(name in cast)
aim((0, -7.5, 4.0), (0, 0.5, 0.9))
FPS, SPEED, CYCLE = 12, 1.2, 1.15              # frames per second, metres per second, seconds per stride cycle
for i in range(args.frames):
    t = i / FPS
    people["p1"].walk(t / CYCLE)
    people["p1"].stand_on_ground((-3.4 + SPEED * t, 1.3), 90)
    people["p4"].walk(t / CYCLE * 1.06 + 0.4)
    people["p4"].stand_on_ground((3.4 - SPEED * 1.1 * t, -0.2), -90)
    people["s2"].walk(t / CYCLE * 0.95 + 0.15)
    people["s2"].stand_on_ground((1.9, 5.5 - SPEED * 0.8 * t), 8)
    if args.save_blend:
        for name in cast:
            rig = people[name].rig
            rig.keyframe_insert("location", frame=i + 1)
            rig.keyframe_insert("rotation_euler", frame=i + 1)
            for bone in ("upperleg01", "lowerleg01", "foot", "upperarm01", "lowerarm01"):
                for side in "LR":
                    rig.pose.bones[f"{bone}.{side}"].keyframe_insert("rotation_quaternion", frame=i + 1)
    labels = label(cast)
    stem = f"seq_{i:04d}"
    t0 = time.time()
    render(stem)
    meta.append({"file": stem, "kind": "sequence", "ground": kind, "light": weather, "camera_height_m": 4.0,
                 "people": labels, "seconds": round(time.time() - t0, 2)})
    print("SEQ", i, len(labels), meta[-1]["seconds"], flush=True)

save()
if args.save_blend:
    scene.frame_start, scene.frame_end, scene.render.fps = 1, args.frames, 12
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(DATA / "walk_view.blend"))
    print("SAVED", DATA / "walk_view.blend")
print("DONE")
