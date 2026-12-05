"""Version 3 data generator: people in a downloaded scene, rendered from drone viewpoints into one batch of a data pool.

    blender --background --disable-autoexec ../environments/<name>/scene.blend --python env_render.py -- \
        --batch synthetic_data/v3_2026-12-04_evidence_labels/batches/a --stills 200 --seed 101

Writes <batch>/frames/<scene>/still_NNNN.png (the render), id_NNNN.png (identification pass) and meta.json. Never
writes outside its own batch folder (docs/DATA_POOLS.md). Crops and three-way labels are made afterwards by
prepare_v3.py from the identification pass, by the rule in pool.json.

Per still (2026-12-04 design, docs/DATA_QUALITY_SPEC.md):
- scene mix: 18% without the target, 12% the target alone, otherwise 2-6 people including the target;
- cast: ten built MPFB bodies (heights 1.58-1.85 m, both sexes, three builds, two short-sleeved), each with MPFB
  trousers and short hair or the plain cap (no long hair), skin, hair and trouser colours drawn per still;
- roles: the target on a random long-sleeve body; the others the same cloth without print, plain blue long sleeves,
  navy, blue short sleeves or another colour; every top is cut from the same cloth (no fabric shortcut);
- poses: relaxed motion capture (normal, feminine, masculine styles), half facing away from the camera;
- light: a Poly Haven sky by light kind (sun, low sun, overcast), training skies for training scenes and the held-out
  skies for test-only scenes, with camera auto-exposure; AgX view transform;
- camera: 66 degrees, 1536 x 864, 4-18 m from the group, 3-8 m above it;
- split, fixed at render time: test-only scenes are "test"; in training scenes every tenth still is "val".
Version 3.1 options (each changes the generator, so they belong to a version of their own): --no-target 0.25, --weather mix
(weather.py: haze, fog, rain, snow, dawn and dusk, high sun, with their own random stream so a seed gives the same scene in
any weather) and --camera (motion blur, sensor noise, JPEG). The identification pass replaces materials slot by slot
(fixed 2026-12-04; check_id_pass.py).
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

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from env_common import (DOWN, aim, auto_expose, cast, id_pass, match_render, new_camera, render_to,  # noqa: E402
                        setup_cycles, surfaces_below)
from env_compose import COMPOSE  # noqa: E402
from env_scenes import SCENES  # noqa: E402
from people import TEXTURES, Person  # noqa: E402
from sky_common import Sky, kind_of, pool  # noqa: E402

args = argparse.ArgumentParser()
args.add_argument("--batch", required=True, help="batch folder of a version pool, e.g. synthetic_data/v3_.../batches/a")
args.add_argument("--stills", type=int, default=100)
args.add_argument("--start", type=int, default=0, help="first still number (to extend a batch's scene without overwriting)")
args.add_argument("--seed", type=int, default=101)
args.add_argument("--samples", type=int, default=32)
args.add_argument("--lights", default="sun,low_sun,overcast")
args.add_argument("--styles", default="normal,feminine,masculine,masculinity")
args.add_argument("--weather", default="none", help="none (version 3), mix (weather.KINDS weights) or one kind, e.g. fog; anything but none changes the generator, so it belongs to a new version")
args.add_argument("--no-target", type=float, default=0.18, help="share of stills without the target (version 3: 0.18; 3.1: 0.25); the target alone is the next 0.12")
args.add_argument("--cpu", action="store_true", help="render on the processor instead of the graphics card (for crash tests)")
args.add_argument("--no-persistent", action="store_true", help="render without Cycles persistent data (same images; avoids crashes when weather adds and deletes objects and nodes between renders)")
args.add_argument("--camera", action="store_true", help="bake camera effects (motion blur, sensor noise, JPEG) into stills; changes the generator like --weather")
args = args.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

NAME = Path(bpy.data.filepath).parent.name
CFG = SCENES[NAME]
BATCH = (HERE / args.batch).resolve() if not Path(args.batch).is_absolute() else Path(args.batch)
OUT = BATCH / "frames" / NAME
OUT.mkdir(parents=True, exist_ok=True)
META = OUT / "meta.json"
# Several processes may render one scene at once (render_queue.py, each a range of still numbers): each keeps its own
# records in meta_part_<start>.json and rewrites meta.json as the union of every part and the old meta.json.
PART = OUT / f"meta_part_{args.start:04d}.json"
W, H = 1536, 864
rng = random.Random(args.seed + args.start)
random.seed(args.seed + args.start)
start = time.time()

scene = bpy.context.scene
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
scene.frame_set(scene.frame_current)
if CFG.get("compose"):
    COMPOSE[CFG["compose"]]()
if CFG["match"]:
    match_render()

SKIN = [(222, 182, 160), (196, 150, 124), (150, 108, 84), (104, 70, 52), (176, 128, 98)]
HAIR = [(22, 17, 14), (46, 30, 22), (112, 76, 44), (150, 120, 80)]
LEGS = [(60, 66, 78), (30, 32, 38), (72, 92, 128), (140, 128, 104), (77, 72, 64), (110, 112, 116), (52, 58, 46), (120, 96, 70)]
BLUES = [(30, 70, 160), (45, 90, 185), (22, 52, 128), (60, 100, 170), (35, 60, 150)]
NAVY = [(20, 28, 60), (28, 36, 72), (24, 30, 50)]
COLOURS = [(24, 24, 26), (206, 205, 200), (128, 130, 134), (150, 34, 36), (40, 84, 52), (196, 160, 40), (186, 170, 140),
           (100, 40, 50), (90, 60, 120), (200, 110, 40), (60, 110, 120), (230, 230, 225)]
CAST = {   # name: height m, gender (0 female, 1 male), weight, sleeves
    "b01": (1.62, 0.0, 0.5, "long"), "b02": (1.70, 0.0, 0.4, "long"), "b03": (1.78, 1.0, 0.5, "long"),
    "b04": (1.85, 1.0, 0.6, "long"), "b05": (1.66, 0.0, 0.7, "long"), "b06": (1.74, 1.0, 0.35, "long"),
    "b07": (1.80, 1.0, 0.65, "long"), "b08": (1.58, 0.0, 0.45, "long"), "b09": (1.76, 1.0, 0.5, "short"),
    "b10": (1.68, 0.0, 0.5, "short"),
}
MPFB_DATA = Path(os.environ["APPDATA"]) / "Blender Foundation" / "Blender" / "5.3" / "extensions" / ".user" / "blender_org" / "mpfb" / "data"
TROUSERS = ["elvs_male_trouser", "mindfront_male_trousers_1", "mindfront_female_trousers_1", "punkduck_male_classic_jeans",
            "elvs_jeans_straight_leg", "cortu_cargo_pants", "toigo_wool_pants", "mindfront_male_trousers_2"]
SHORT_HAIR = [None, "culturalibre_hair_14", "elvs_short_side_do", "cortu_short_messy_hair", "elvs_grump_hair",
              "littleright_bobcut_hair", "toigo_blunt_bob"]
dress = random.Random(args.seed + 3)
people, outfit = {}, {}
for name, (height, gender, weight, sleeves) in CAST.items():
    pants, hair = dress.choice(TROUSERS), dress.choice(SHORT_HAIR)
    spec = {"height": height, "gender": gender, "weight": weight, "top": (128, 130, 134), "sleeves": sleeves,
            "skin": SKIN[1], "hair": HAIR[0], "legs": LEGS[0], "shoes": (35, 36, 40),
            "pants_asset": MPFB_DATA / "clothes" / pants / f"{pants}.mhclo"}
    if hair:
        spec["hair_asset"] = MPFB_DATA / "hair" / hair / f"{hair}.mhclo"
    outfit[name] = {"height": height, "gender": gender, "weight": weight, "sleeves": sleeves, "trousers": pants, "hair": hair}
    people[name] = Person(name, spec)
    people[name].show(False)
LONG = [n for n, c in CAST.items() if c[3] == "long"]
CODE = {n: k for k, n in enumerate(CAST)}
library = json.loads((HERE / "out" / "mocap_poses.json").read_text())
STYLES = set(args.styles.split(","))
by_kind = {k: [p for p in library["poses"] if p["kind"] == k and p["clip"].split("_")[2] in STYLES] for k in ("walk", "turn", "stand")}
build_seconds = round(time.time() - start, 1)
bpy.context.view_layer.update()

TOP = CFG["z"][1] + 60
sky = Sky(scene)
setup_cycles(args.samples, W, H)
if args.no_persistent:
    scene.render.use_persistent_data = False
if args.cpu:
    scene.cycles.device = "CPU"
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 10
scene.view_settings.view_transform, scene.view_settings.look = "AgX", "None"
cam = new_camera("v3_cam")
scene.camera = cam
weather = None
wrng = random.Random(args.seed + args.start + 7919)   # weather has its own random stream: the same seed gives the same scene in any weather
if args.weather != "none" or args.camera:
    from weather import OVERCAST_ONLY, Weather
    weather = Weather(scene, cam, sky, W, H)


def ground_at(x, y, near=None):
    for point, normal, obj in surfaces_below(x, y, TOP):
        if obj.name in CFG["ground"] and CFG["z"][0] <= point.z <= CFG["z"][1] and normal.z > 0.85:
            if near is None or abs(point.z - near) < 0.8:
                return point.z
    return None


def standable(x, y, near=None):
    z = ground_at(x, y, near)
    if z is None or cast((x, y, z + CFG["gap"]), (0, 0, 1), 2.15 - CFG["gap"]):
        return None
    if CFG["open_sky"] and cast((x, y, z + 2.2), (0, 0, 1), 60):
        return None
    for k in range(8):
        a = k * math.pi / 4
        if any(cast((x, y, z + h), (math.cos(a), math.sin(a), 0), 0.4) for h in (0.8, 1.5)):
            return None
    return z


def clear_line(origin, target, slack=0.3):
    d = Vector(target) - Vector(origin)
    return cast(origin, d, d.length - slack) is None


def good_frame(eye, target):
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
    for attempt in range(4000):
        x, y = random.uniform(*CFG["x"]), random.uniform(*CFG["y"])
        z = standable(x, y)
        if z is None:
            continue
        around = [ground_at(x + 1.5 * math.cos(k * math.pi / 3), y + 1.5 * math.sin(k * math.pi / 3), z) for k in range(6)]
        if sum(g is not None and abs(g - z) < 0.6 for g in around) < 4:
            continue
        for _ in range(25):
            azimuth, distance, height = random.uniform(-math.pi, math.pi), random.uniform(4, 18), random.uniform(3, 8)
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


def place(names, focus, azimuth, distance):
    side, towards = Vector((-math.sin(azimuth), math.cos(azimuth), 0)), Vector((math.cos(azimuth), math.sin(azimuth), 0))
    spots = {}
    for name in names:
        for _ in range(200):
            spread = min(distance, 10)
            offset = side * random.uniform(-0.45, 0.45) * spread + towards * random.uniform(-0.35, 0.25) * spread
            x, y = focus.x + offset.x, focus.y + offset.y
            if any(math.dist((x, y), other[:2]) < 0.7 for other in spots.values()):
                continue
            z = standable(x, y, focus.z)
            if z is not None:
                spots[name] = (x, y, z)
                break
    return spots


def project(name):
    """Full projected box (hidden parts included), distance and ray-cast visible share for one person."""
    person = people[name]
    dg = bpy.context.evaluated_depsgraph_get()
    pts, probes = [], []
    for obj in (person.top, person.under, *getattr(person, "extras", [])):
        ev = obj.evaluated_get(dg)
        co = np.empty(len(ev.data.vertices) * 3)
        ev.data.vertices.foreach_get("co", co)
        m = np.array(ev.matrix_world)
        world = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
        pts.append(world)
        probes.extend(world[random.sample(range(len(world)), 40)])
    pts = np.vstack(pts)
    uvw = np.array([world_to_camera_view(scene, cam, Vector(p)) for p in pts[::4]])
    if (uvw[:, 2] <= 0).any():
        return None
    xs, ys = uvw[:, 0] * W, (1 - uvw[:, 1]) * H
    box = [max(0.0, xs.min()), max(0.0, ys.min()), min(float(W), xs.max()), min(float(H), ys.max())]
    if box[2] - box[0] < 3 or box[3] - box[1] < 6:
        return None
    seen = sum(bool((h := cast(cam.location, Vector(p) - cam.location, (Vector(p) - cam.location).length + 0.3)) and h[2].get("person") == name)
               for p in probes)
    return {"box_full": [round(float(b), 1) for b in box], "visible_raycast": round(seen / len(probes), 2),
            "distance_m": round(float((Vector(person.rig.location) - cam.location).length), 2)}


def read_json(path):
    for _ in range(20):                       # another process may be replacing it this instant
        try:
            return json.loads(path.read_text())
        except (OSError, ValueError):
            time.sleep(0.2)
    return None


def write_json(path, data):
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, indent=1))
    for _ in range(50):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:               # a reader has it open (Windows)
            time.sleep(0.2)
    raise RuntimeError(f"could not replace {path}")


def all_records():
    """Every still recorded for this scene so far: the old meta.json plus every process's part file."""
    images, runs = {}, []
    for f in [META, *sorted(OUT.glob("meta_part_*.json"))]:
        d = read_json(f) if f.exists() else None
        if d:
            images.update({m["file"]: m for m in d["images"]})
            runs += d.get("runs", [])
    return images, runs


own = read_json(PART) if PART.exists() else None
meta = own["images"] if own else []
done = set(all_records()[0])
failed = 0
for i in range(args.start, args.start + args.stills):
    stem = f"still_{i:04d}"
    if stem in done:
        continue
    split = "test" if CFG["use"] == "testing" else ("val" if i % 10 == 9 else "train")
    t = time.time()
    view = find_view()
    if view is None:
        failed += 1
        print("NO VIEW", i, flush=True)
        continue
    focus, eye, azimuth, target_pt, attempts = view
    for person in people.values():
        person.show(False)
    r = rng.random()
    has_target = r >= args.no_target
    if r < args.no_target:
        group = rng.sample(list(CAST), rng.randint(1, 5))
    elif r < args.no_target + 0.12:
        group = [rng.choice(LONG)]
    else:
        lead = rng.choice(LONG)
        group = [lead] + rng.sample([n for n in CAST if n != lead], rng.randint(1, 5))
    spots = place(group, focus, azimuth, (eye - focus).length)
    target_body = group[0] if has_target and group[0] in spots else None
    roles, poses, looks_of = {}, {}, {}
    for name, (x, y, z) in spots.items():
        person = people[name]
        person.show(True)
        colours = {"skin": rng.choice(SKIN), "hair": rng.choice(HAIR), "legs": rng.choice(LEGS)}
        if name == target_body:
            role = "target"
            person.restyle("target", shirt=(rng.uniform(0.9, 1.2), rng.uniform(0.85, 1.0), 0.5), **colours)
        elif CAST[name][3] == "long":
            role = rng.choices(["blue_long_exact", "blue_long", "navy_long", "color"], [0.30, 0.18, 0.12, 0.40])[0]
        else:
            role = rng.choices(["blue_short", "color"], [0.40, 0.60])[0]
        if role == "blue_long_exact":
            person.restyle("blue_long_exact", shirt=(rng.uniform(0.9, 1.2), rng.uniform(0.85, 1.0), 0.5), **colours)
        elif role in ("blue_long", "blue_short"):
            person.restyle("color", top=rng.choice(BLUES), grain=rng.uniform(0.5, 1.0), **colours)
        elif role == "navy_long":
            person.restyle("color", top=rng.choice(NAVY), grain=rng.uniform(0.5, 1.0), **colours)
        elif role == "color":
            person.restyle("color", top=rng.choice(COLOURS), grain=rng.uniform(0.4, 1.0), **colours)
        roles[name] = role
        looks_of[name] = colours
        toward_cam = math.degrees(math.atan2(eye.y - y, eye.x - x)) + 90             # heading 0 faces -Y
        turn = rng.choices([180, 90, -90, 0], [0.45, 0.15, 0.15, 0.25])[0] + rng.uniform(-35, 35)
        kind = rng.choice(["walk", "turn", "walk", "stand"])
        chosen = rng.choice(by_kind[kind])
        person.mocap(chosen["p"], library["joints"])
        poses[name] = {"clip": f'{chosen["clip"]}@{chosen["frame"]}', "kind": kind,
                       "heading_to_camera_deg": round(((turn + 180) % 360) - 180, 1)}     # 0 faces the camera, 180 back to it
        person.stand_on_ground((x, y), toward_cam + turn)
        person.rig.location.z += z
    aim(cam, eye, target_pt)
    bpy.context.view_layer.update()
    wkind = (weather.pick(wrng, args.weather) if args.weather != "none" else "clear") if weather else None
    sky_kind = rng.choices(args.lights.split(","), [0.35, 0.35, 0.30][:len(args.lights.split(","))])[0]
    sky_name = rng.choice(pool(sky_kind, "testing" if split == "test" else "training"))
    if wkind in (OVERCAST_ONLY if weather else ()):         # from the weather's own stream, so the scene stream is untouched
        sky_kind = "overcast"
        sky_name = wrng.choice(pool(sky_kind, "testing" if split == "test" else "training"))
    sun_az = rng.uniform(0, 360)
    sun_el = sky.use(sky_name, sun_az)
    wmeta = weather.apply(wkind, wrng, sky_name, sun_az, split) if weather else None
    if wmeta and "sun_elevation" in wmeta:
        sun_el = wmeta["sun_elevation"]
    scene.view_settings.exposure = 0.0
    exposure = auto_expose(OUT / "_meter.png")
    people_meta = []
    for name in spots:
        p = project(name)
        if p is None:
            continue
        people_meta.append({"body": name, "code": CODE[name], "role": roles[name], "target": roles[name] == "target",
                            **p, **poses[name], "colours": looks_of[name]})
    search = round(time.time() - t, 1)
    t = time.time()
    render_to(OUT / f"{stem}.png")
    if weather and args.camera:
        wmeta["camera_effects"] = weather.camera_effects(OUT / f"{stem}.png", wrng)
    seconds = round(time.time() - t, 2)
    t = time.time()
    if weather:
        with weather.suspended():
            ids, area, printed = id_pass([(CODE[n], people[n]) for n in spots], OUT / f"id_{i:04d}.png", TEXTURES)
        for item in people_meta:
            item["transmittance"] = weather.transmittance(item["distance_m"], wmeta)
        weather.clear()
    else:
        ids, area, printed = id_pass([(CODE[n], people[n]) for n in spots], OUT / f"id_{i:04d}.png", TEXTURES)
    for item in people_meta:
        mine = ids == item["code"]
        n = int(mine.sum())
        item["pixels"] = n
        if n:
            ys, xs = np.nonzero(mine)
            item["box_visible"] = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
            item["area_px"] = int((area & mine).sum())
            item["print_px"] = int((printed & mine).sum())
    id_seconds = round(time.time() - t, 2)
    meta.append({"file": stem, "split": split, "scene": NAME, "scene_use": CFG["use"], "has_target": target_body is not None,
                 "sky": sky_name, "light": kind_of(sky_name), "sun_azimuth": round(sun_az, 1), "sun_elevation": sun_el,
                 "exposure_stops": exposure, "camera": [round(v, 2) for v in eye], "focus": [round(v, 2) for v in focus],
                 "camera_height_m": round(eye.z - focus.z, 2), "people": people_meta, "search_attempts": attempts,
                 "search_seconds": search, "seconds": seconds, "id_seconds": id_seconds, **({"weather": wmeta} if wmeta else {})})
    print("V3", NAME, stem, split, len(spots), "people", "target" if target_body else "no target", sky_name, seconds, id_seconds, flush=True)
    run = {"start": args.start, "stills": args.stills, "seed": args.seed, "rng_seed": args.seed + args.start, "pid": os.getpid()}
    write_json(PART, {"runs": [run], "images": meta})
    images, runs = all_records()
    write_json(META, {"scene": NAME, "scene_use": CFG["use"], "batch": BATCH.name, "seed": args.seed,
                      "samples": args.samples, "lights": args.lights, "width": W, "height": H, "fov_deg": 66,
                      "view_transform": "AgX", "textures": str(TEXTURES), "cast": outfit, "styles": args.styles,
                      "build_seconds": build_seconds, "failed_views": failed,
                      "runs": sorted({r["start"]: r for r in runs}.values(), key=lambda r: r["start"]),
                      "images": [images[k] for k in sorted(images)]})
(OUT / "_meter.png").unlink(missing_ok=True)
print("DONE", NAME, len(meta), "stills", failed, "failed", round(time.time() - start, 1), "s", flush=True)
