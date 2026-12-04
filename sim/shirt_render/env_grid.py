"""Solo test grid: the target alone in a downloaded scene, swept over heading, distance and light, for testing only.

    blender --background --disable-autoexec ../environments/<name>/scene.blend --python env_grid.py -- [--out grid]

One spot per scene and one camera bearing; the camera stays 4 m above the person's ground (a following drone's
height, assumed) and steps back 5, 10 and 15 m; the person turns through 12 headings (0 = facing the camera, 180 = back
to it) in one relaxed standing pose; each of three held-out Poly Haven skies (sky_common.HELD_OUT: sun, low sun,
overcast) lights the scene with its sun 60 degrees off the camera's bearing. Exposure is metered (env_common.auto_expose,
centre-weighted, aiming at the real video's median brightness) once per sky and distance, as a phone camera would. 66 degree view, 1536 x 864 (Camera
Module 3 standard, tracking resolution), AgX view transform in every scene so the blue is graded the same way.
The person: 1.70 m, the owner's shirt (photo textures, fitted cut), MPFB khaki trousers, the plain cap (no long hair).
Nothing here is for training. Writes ../environments/<name>/<out>/grid_*.png and meta.json (box, visible share,
heading, distance, sky for every image). The downloaded file is never saved over.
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
from env_common import DOWN, aim, auto_expose, cast, match_render, new_camera, render_to, setup_cycles, surfaces_below  # noqa: E402
from env_compose import COMPOSE  # noqa: E402
from env_scenes import SCENES  # noqa: E402
from people import TEXTURES, Person  # noqa: E402
from sky_common import HELD_OUT, Sky, kind_of  # noqa: E402

args = argparse.ArgumentParser()
args.add_argument("--out", default="grid")
args.add_argument("--seed", type=int, default=7)
args.add_argument("--samples", type=int, default=32)
args.add_argument("--distances", default="5,10,15")
args.add_argument("--headings", type=int, default=12)
args.add_argument("--height", type=float, default=4.0)
args.add_argument("--skies", default="rural_asphalt_road,autumn_park,tiergarten")
args.add_argument("--sun-off", type=float, default=60.0, help="sun bearing, degrees off the camera's bearing from the person")
args.add_argument("--limit", type=int, default=0, help="stop after this many images (0 = all), for a quick check")
args = args.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
DIST = [float(d) for d in args.distances.split(",")]
SKY_NAMES = args.skies.split(",")
assert all(n in HELD_OUT for n in SKY_NAMES), "the test grid uses held-out skies only"

NAME = Path(bpy.data.filepath).parent.name
CFG = SCENES[NAME]
OUT = Path(bpy.data.filepath).parent / args.out
OUT.mkdir(exist_ok=True)
W, H = 1536, 864
random.seed(args.seed)
start = time.time()

scene = bpy.context.scene
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
scene.frame_set(scene.frame_current)
if CFG.get("compose"):
    COMPOSE[CFG["compose"]]()
if CFG["match"]:
    match_render()

MPFB_DATA = Path(os.environ["APPDATA"]) / "Blender Foundation" / "Blender" / "5.3" / "extensions" / ".user" / "blender_org" / "mpfb" / "data"
person = Person("t", {"height": 1.70, "gender": 0.5, "top": "target", "sleeves": "long", "skin": (150, 108, 84),
                      "hair": (22, 17, 14), "legs": (77, 72, 64), "shoes": (30, 30, 34),
                      "pants_asset": MPFB_DATA / "clothes" / "elvs_male_trouser" / "elvs_male_trouser.mhclo"})
person.restyle("target", shirt=(1.0, 1.0, 0.5))
library = json.loads((Path(__file__).resolve().parent / "out" / "mocap_poses.json").read_text())
STAND = next(p for p in library["poses"] if p["kind"] == "stand" and p["clip"].split("_")[2] == "normal")
person.mocap(STAND["p"], library["joints"])

TOP = CFG["z"][1] + 60
setup_cycles(args.samples, W, H)
scene.view_settings.view_transform = "AgX"
cam = new_camera("grid_cam")
scene.camera = cam
sky = Sky(scene)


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
        if any(cast((x, y, z + h), (math.cos(a), math.sin(a), 0), 0.5) for h in (0.8, 1.5)):
            return None
    return z


def clear(a, b, slack=0.4):
    d = Vector(b) - Vector(a)
    return cast(a, d, d.length - slack) is None


def frame_ok(eye, target):
    """No void below the horizon and nothing large against the lens (as env_test.py)."""
    aim(cam, eye, target)
    top_right, bottom_right, bottom_left, _ = cam.data.view_frame(scene=scene)
    close = 0
    for u in (0.02, 0.26, 0.5, 0.74, 0.98):
        for v in (0.02, 0.5, 0.98):
            point = bottom_left.lerp(bottom_right, u) + (top_right - bottom_right) * v
            direction = (cam.matrix_world @ point - eye).normalized()
            hit = cast(eye, direction, 600)
            if hit is None and direction.z < -0.02:
                return False
            close += hit is not None and (hit[0] - eye).length < 1.5
    return close <= 1


def find_line():
    """A standable spot and a bearing from which the person is in clear view at every grid distance."""
    for attempt in range(6000):
        x, y = random.uniform(*CFG["x"]), random.uniform(*CFG["y"])
        z = standable(x, y)
        if z is None:
            continue
        around = [ground_at(x + 1.5 * math.cos(k * math.pi / 3), y + 1.5 * math.sin(k * math.pi / 3), z) for k in range(6)]
        if sum(g is not None and abs(g - z) < 0.5 for g in around) < 5:
            continue
        for _ in range(16):
            bearing = random.uniform(-math.pi, math.pi)
            ok = True
            for d in DIST:
                eye = Vector((x + d * math.cos(bearing), y + d * math.sin(bearing), z + args.height))
                below = cast(eye, DOWN, 30)
                if below is None or (eye - below[0]).length < 1.5 or any(cast(eye, v, 0.6) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1))):
                    ok = False
                    break
                if not all(clear(eye, (x, y, z + h)) for h in (0.3, 1.0, 1.6)) or not frame_ok(eye, Vector((x, y, z + 1.0))):
                    ok = False
                    break
            if ok:
                return Vector((x, y, z)), bearing, attempt
    return None


def label():
    bpy.context.view_layer.update()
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
    xs, ys = uvw[:, 0] * W, (1 - uvw[:, 1]) * H
    box = [max(0, xs.min()), max(0, ys.min()), min(W, xs.max()), min(H, ys.max())]
    seen = sum(bool((h := cast(cam.location, Vector(p) - cam.location, (Vector(p) - cam.location).length + 0.3)) and h[2].get("person") == "t")
               for p in probes)
    return [round(float(b), 1) for b in box], round(seen / len(probes), 2)


line = find_line()
if line is None:
    print("NO LINE", NAME, flush=True)
    sys.exit(1)
focus, bearing, attempts = line
toward_cam = math.degrees(bearing) + 90                         # heading that faces the camera (heading 0 faces -Y)
sun_dir = bearing + math.radians(args.sun_off)
sun_az = math.degrees(math.atan2(math.cos(sun_dir), -math.sin(sun_dir)))   # sky_common azimuth for that direction
meta, n = [], 0
for sky_name in SKY_NAMES:
    elevation = sky.use(sky_name, sun_az)
    for d in DIST:
        eye = Vector((focus.x + d * math.cos(bearing), focus.y + d * math.sin(bearing), focus.z + args.height))
        person.stand_on_ground((focus.x, focus.y), toward_cam)       # meter once per sky and distance, facing the camera
        person.rig.location.z += focus.z
        aim(cam, eye, Vector((focus.x, focus.y, focus.z + 0.95)))
        scene.view_settings.exposure = 0.0
        exposure = auto_expose(OUT / "_meter.png")
        for k in range(args.headings):
            heading = k * 360 / args.headings
            person.stand_on_ground((focus.x, focus.y), toward_cam + heading)
            person.rig.location.z += focus.z
            aim(cam, eye, Vector((focus.x, focus.y, focus.z + 0.95)))
            box, visible = label()
            stem = f"grid_{kind_of(sky_name)}_{int(d):02d}m_{int(heading):03d}"
            t = time.time()
            render_to(OUT / f"{stem}.png")
            meta.append({"file": stem, "sky": sky_name, "light": kind_of(sky_name), "sun_elevation": elevation,
                         "distance_m": d, "camera_height_m": args.height, "heading": heading, "exposure_stops": exposure,
                         "view": "front" if min(heading, 360 - heading) < 60 else "back" if abs(heading - 180) < 60 else "side",
                         "box": box, "visible": visible, "seconds": round(time.time() - t, 2)})
            print("GRID", NAME, stem, meta[-1]["seconds"], flush=True)
            n += 1
            (OUT / "meta.json").write_text(json.dumps({"scene": NAME, "use": "grid (test only)", "width": W, "height": H,
                                                       "focus": [round(v, 2) for v in focus], "bearing_deg": round(math.degrees(bearing), 1),
                                                       "sun_off_deg": args.sun_off, "pose": f'{STAND["clip"]}@{STAND["frame"]}',
                                                       "textures": str(TEXTURES), "view_transform": "AgX", "search_attempts": attempts,
                                                       "images": meta}, indent=1))
            if args.limit and n >= args.limit:
                break
        if args.limit and n >= args.limit:
            break
    if args.limit and n >= args.limit:
        break
(OUT / "_meter.png").unlink(missing_ok=True)
print("DONE", NAME, len(meta), "images", round(time.time() - start, 1), "s", flush=True)
