"""Put walking people into a downloaded scene, render stills from drone viewpoints and write labels.

    blender --background --disable-autoexec ../environments/<name>/scene.blend --python env_test.py -- --stills 10

People (updated 2026-12-04): shirt textures from the owner's photos and the cut fitted to them (people.py defaults);
MPFB trousers on everyone (several styles, colour per still); short MPFB hair or the plain cap per person (no long
hair); motion-capture poses from mocap_poses.py in relaxed styles; the target role moves between the long-sleeve
people each still, so body, hair and trousers carry no information about which one is the target. Camera: 66 degree
view at 1536 x 864 (Camera Module 3 standard lens, tracking resolution).

Writes ../environments/<name>/test/ (images and meta.json in the same form walk_scene.py writes).
The downloaded file is never saved over.
"""
import argparse
import json
import math
import os
import random
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from env_common import (DOWN, aim, auto_expose, cast, daylight, match_render, new_camera, person_mask,  # noqa: E402
                        render_to, setup_cycles, surfaces_below)
from env_compose import COMPOSE  # noqa: E402
from env_scenes import SCENES  # noqa: E402
from people import TEXTURES, Person  # noqa: E402
from sky_common import Sky, kind_of, pool  # noqa: E402

args = argparse.ArgumentParser()
args.add_argument("--stills", type=int, default=10)
args.add_argument("--seed", type=int, default=7)
args.add_argument("--samples", type=int, default=32)
args.add_argument("--out", default="test", help="output folder name beside scene.blend (test = the 2026-12-02 run)")
args.add_argument("--width", type=int, default=1536)
args.add_argument("--height", type=int, default=864)
args.add_argument("--mocap", default=str(Path(__file__).resolve().parent / "out" / "mocap_poses.json"),
                  help="pose library from mocap_poses.py, or 'none' for the scripted walk")
args.add_argument("--styles", default="normal,feminine,masculine,masculinity", help="motion styles to use, or all")
args.add_argument("--sky", default="scene", help="scene (its own lighting) or Poly Haven light kinds to mix, e.g. "
                  "sun,low_sun,overcast (training scenes use training skies, testing scenes the held-out ones)")
args.add_argument("--plain", action="store_true", help="people as before 2026-12-04: no trousers or hair assets, scripted walk")
args = args.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

NAME = Path(bpy.data.filepath).parent.name
CFG = SCENES[NAME]
OUT = Path(bpy.data.filepath).parent / args.out
OUT.mkdir(exist_ok=True)
W, H = args.width, args.height
random.seed(args.seed)
start = time.time()

scene = bpy.context.scene
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
scene.frame_set(scene.frame_current)
if CFG.get("compose"):
    COMPOSE[CFG["compose"]]()
if CFG["match"]:
    print("VIEWPORT NODES REPLACED", match_render(), flush=True)

SKIN = [(222, 182, 160), (196, 150, 124), (150, 108, 84), (104, 70, 52)]
HAIR = [(22, 17, 14), (46, 30, 22), (112, 76, 44)]
LEGS = [(60, 66, 78), (30, 32, 38), (72, 92, 128), (140, 128, 104), (77, 72, 64), (110, 112, 116), (52, 58, 46)]
CAST = {   # name: height, gender, sleeves, role (the target role moves between the long-sleeve people each still)
    "p1": (1.78, 1.0, "long", "target"), "p4": (1.81, 1.0, "long", "blue_long_exact"),
    "p3": (1.67, 0.0, "long", "color"), "s2": (1.84, 1.0, "short", "color"),
}
MPFB_DATA = Path(os.environ["APPDATA"]) / "Blender Foundation" / "Blender" / "5.3" / "extensions" / ".user" / "blender_org" / "mpfb" / "data"
TROUSERS = ["elvs_male_trouser", "mindfront_male_trousers_1", "mindfront_female_trousers_1", "punkduck_male_classic_jeans",
            "elvs_jeans_straight_leg", "cortu_cargo_pants", "toigo_wool_pants", "mindfront_male_trousers_2"]
SHORT_HAIR = [None, "culturalibre_hair_14", "elvs_short_side_do", "cortu_short_messy_hair", "elvs_grump_hair",
              "littleright_bobcut_hair", "toigo_blunt_bob"]               # None: the plain cap
dress = random.Random(args.seed + 3)                                      # outfit picks off the main stream
people, outfit = {}, {}
for name, (height, gender, sleeves, _) in CAST.items():
    spec = {"height": height, "gender": gender, "top": (128, 130, 134), "sleeves": sleeves,
            "skin": SKIN[1], "hair": HAIR[0], "legs": LEGS[0], "shoes": (35, 36, 40)}
    pants, hair = dress.choice(TROUSERS), dress.choice(SHORT_HAIR)
    if not args.plain:
        spec["pants_asset"] = MPFB_DATA / "clothes" / pants / f"{pants}.mhclo"
        if hair:
            spec["hair_asset"] = MPFB_DATA / "hair" / hair / f"{hair}.mhclo"
    outfit[name] = {"trousers": None if args.plain else pants, "hair": None if args.plain else hair}
    people[name] = Person(name, spec)
    people[name].show(False)
LONG = [n for n, c in CAST.items() if c[2] == "long"]
library = None if args.plain or args.mocap == "none" else json.loads(Path(args.mocap).read_text())
STYLES = None if args.styles == "all" else set(args.styles.split(","))
by_kind = {k: [p for p in library["poses"] if p["kind"] == k and (STYLES is None or p["clip"].split("_")[2] in STYLES)]
           for k in ("walk", "turn", "stand")} if library else {}
poser = random.Random(args.seed + 4)
build_seconds = round(time.time() - start, 1)
bpy.context.view_layer.update()

TOP = CFG["z"][1] + 60
sky = None if args.sky == "scene" else Sky(scene)
looks = random.Random(args.seed + 5)                   # sky picks off the main stream
setup_cycles(args.samples, W, H)
cam = new_camera("test_cam")
scene.camera = cam


def ground_at(x, y, near=None):
    """Height of the standing surface at (x, y), or None."""
    for point, normal, obj in surfaces_below(x, y, TOP):
        if obj.name in CFG["ground"] and CFG["z"][0] <= point.z <= CFG["z"][1] and normal.z > 0.85:
            if near is None or abs(point.z - near) < 0.8:
                return point.z
    return None


def standable(x, y, near=None):
    """Ground height if a person fits here: nothing through the body, and open sky where the scene asks for it."""
    z = ground_at(x, y, near)
    if z is None:
        return None
    if cast((x, y, z + CFG["gap"]), (0, 0, 1), 2.15 - CFG["gap"]):
        return None
    if CFG["open_sky"] and cast((x, y, z + 2.2), (0, 0, 1), 60):
        return None
    for k in range(8):
        a = k * math.pi / 4
        for height in (0.8, 1.5):
            if cast((x, y, z + height), (math.cos(a), math.sin(a), 0), 0.4):
                return None
    return z


def clear_line(origin, target, slack=0.3):
    d = Vector(target) - Vector(origin)
    return cast(origin, d, d.length - slack) is None


def good_frame(eye, target):
    """No void below the horizon (past the edge of the terrain) and nothing large right against the lens."""
    aim(cam, eye, target)
    top_right, bottom_right, bottom_left, _ = cam.data.view_frame(scene=scene)
    close = 0
    for u in (0.02, 0.18, 0.34, 0.5, 0.66, 0.82, 0.98):
        for v in (0.02, 0.26, 0.5, 0.74, 0.98):
            point = bottom_left.lerp(bottom_right, u) + (top_right - bottom_right) * v
            direction = (cam.matrix_world @ point - eye).normalized()
            hit = cast(eye, direction, 600)
            if hit is None and direction.z < -0.02:
                return False
            close += hit is not None and (hit[0] - eye).length < 1.5
    return close <= 1


def find_view():
    """A spot with fairly level ground around it and a camera position that can see it."""
    for attempt in range(4000):
        x, y = random.uniform(*CFG["x"]), random.uniform(*CFG["y"])
        z = standable(x, y)
        if z is None:
            continue
        around = [ground_at(x + 1.5 * math.cos(k * math.pi / 3), y + 1.5 * math.sin(k * math.pi / 3), z) for k in range(6)]
        if sum(g is not None and abs(g - z) < 0.6 for g in around) < 4:
            continue
        for _ in range(25):
            azimuth, distance, height = random.uniform(-math.pi, math.pi), random.uniform(3.5, 14), random.uniform(2.5, 6.0)
            eye = Vector((x + distance * math.cos(azimuth), y + distance * math.sin(azimuth), z + height))
            below = cast(eye, DOWN, 30)
            if below is None or (eye - below[0]).length < 1.5:
                continue
            if any(cast(eye, d, 0.6) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1))):
                continue
            side = Vector((-math.sin(azimuth), math.cos(azimuth), 0))
            marks = [Vector((x, y, z + 1.1)), Vector((x, y, z + 1.6))] + [Vector((x, y, z + 1.2)) + side * s for s in (-1.5, 1.5)]
            seen = [clear_line(eye, m) for m in marks]
            if seen[0] and sum(seen) >= 3:
                target = Vector((x, y, z + random.uniform(0.7, 1.2)))
                if good_frame(eye, target):
                    return Vector((x, y, z)), eye, azimuth, target, attempt
    return None


def place(focus, azimuth, distance):
    """Spread the cast around the spot, mostly across the camera's view."""
    side, towards = Vector((-math.sin(azimuth), math.cos(azimuth), 0)), Vector((math.cos(azimuth), math.sin(azimuth), 0))
    spots = {}
    for name in CAST:
        for _ in range(200):
            offset = side * random.uniform(-0.45, 0.45) * min(distance, 9) + towards * random.uniform(-0.35, 0.25) * min(distance, 9)
            x, y = focus.x + offset.x, focus.y + offset.y
            if any(math.dist((x, y), other[:2]) < 0.8 for other in spots.values()):
                continue
            z = standable(x, y, focus.z)
            if z is not None:
                spots[name] = (x, y, z)
                break
    return spots


def label(shown):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    found = []
    for name in shown:
        person = people[name]
        points, probes = [], []
        for obj in (person.top, person.under, *getattr(person, "extras", [])):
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
            hit = cast(cam.location, d, d.length + 0.3)
            seen += bool(hit and hit[2].get("person") == name)
        found.append({"person": person.role, "body": name, "target": person.is_target, "box": [round(float(b), 1) for b in box],
                      "visible": round(float(seen / len(probes) * inside), 2),
                      "distance_m": round(float((Vector(person.rig.location) - cam.location).length), 2)})
    return found


meta, failed = [], 0
for i in range(args.stills):
    t = time.time()
    view = find_view()
    if view is None:
        failed += 1
        print("NO VIEW", i, flush=True)
        continue
    focus, eye, azimuth, target, attempts = view
    for person in people.values():
        person.show(False)
    spots = place(focus, azimuth, (eye - focus).length)
    order = LONG[:]
    poser.shuffle(order)                               # who wears the target, the same cloth without print, a colour
    roles = {n: ("target", "blue_long_exact", "color")[min(k, 2)] for k, n in enumerate(order)} if not args.plain else {}
    poses = {}
    for name, (x, y, z) in spots.items():
        person = people[name]
        person.show(True)
        colours = {"skin": random.choice(SKIN), "hair": random.choice(HAIR), "legs": random.choice(LEGS)}
        role = roles.get(name, CAST[name][3])
        if role == "color":
            person.restyle(role, top=random.choice([(24, 24, 26), (150, 34, 36), (206, 205, 200), (40, 84, 52)]), grain=0.6, **colours)
        else:
            person.restyle(role, shirt=(random.uniform(0.9, 1.3), random.uniform(0.8, 1.0), 0.5), **colours)
        towards_camera = math.degrees(math.atan2(eye.y - y, eye.x - x)) + 90        # heading 0 faces -Y
        turn = random.choices([180, 90, -90, 0], [0.5, 0.15, 0.15, 0.2])[0]
        step = (random.random(), random.uniform(0.7, 1.1))                      # drawn either way: same scenes
        if library:
            kind = poser.choice(["walk", "turn", "walk", "stand"])
            chosen = poser.choice(by_kind[kind])
            person.mocap(chosen["p"], library["joints"])
            poses[name] = f'{chosen["clip"]}@{chosen["frame"]}'
        else:
            person.walk(*step)
        person.stand_on_ground((x, y), towards_camera + turn + random.uniform(-35, 35))
        person.rig.location.z += z
    aim(cam, eye, target)
    sky_name = None
    if sky:
        sky_name = looks.choice(pool(looks.choice(args.sky.split(",")), CFG["use"]))
        sky.use(sky_name, looks.uniform(0, 360))
    elif CFG["daylight"]:
        daylight(random.uniform(-180, 180), random.uniform(35, 65))
    exposure = None
    if sky:                                            # a Poly Haven sky is scaled to open ground; meter like a camera
        scene.view_settings.exposure = 0.0
        exposure = auto_expose(OUT / "_meter.png")
    labels = label(list(spots))
    search = round(time.time() - t, 1)
    t = time.time()
    render_to(OUT / f"still_{i:04d}.png")
    seconds = round(time.time() - t, 2)
    t = time.time()
    mask = person_mask(OUT / "mask.png")                 # share of each box where the render really shows a person
    for item in labels:
        x0, y0, x1, y1 = (int(round(v)) for v in item["box"])
        item["mask_share"] = round(float(mask[y0:y1, x0:x1].mean()), 3) if x1 > x0 and y1 > y0 else 0.0
    mask_seconds = round(time.time() - t, 2)
    meta.append({"file": f"still_{i:04d}", "kind": "still", "ground": NAME,
                 "light": kind_of(sky_name) if sky_name else "scene", "sky": sky_name, "exposure_stops": exposure,
                 "camera_height_m": round(eye.z - focus.z, 2), "camera": [round(v, 2) for v in eye],
                 "focus": [round(v, 2) for v in focus], "people": labels, "placed": len(spots),
                 "search_attempts": attempts, "search_seconds": search, "seconds": seconds, "mask_seconds": mask_seconds,
                 "roles": {n: people[n].role for n in spots}, "poses": poses})
    print("STILL", i, len(spots), len(labels), search, meta[-1]["seconds"], flush=True)
    (OUT / "meta.json").write_text(json.dumps({"width": W, "height": H, "scene": NAME, "use": CFG["use"], "seed": args.seed,
                                               "view_transform": scene.view_settings.view_transform, "build_seconds": build_seconds,
                                               "failed_views": failed, "outfits": outfit, "mocap": None if library is None else args.mocap,
                                               "styles": args.styles, "textures": str(TEXTURES), "images": meta}, indent=1))
print("DONE", NAME, len(meta), "stills", failed, "failed", round(time.time() - start, 1), "s", flush=True)
