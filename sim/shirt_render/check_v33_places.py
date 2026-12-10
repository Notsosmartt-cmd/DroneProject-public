"""Look at the version 3.3 composed places before they go into a batch (env_compose_v33.py).

    blender --background ../environments/grass_trees/scene.blend --python check_v33_places.py -- OUT_DIR PLACE [SEED]

PLACE is street, street_test or woodland_test. Composes the place in the opened file (as env_render.py would), then renders
three small views from about 6 m up looking across it into OUT_DIR/<place>_<seed>_<k>.png and prints the composer's record.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from env_compose_v33 import COMPOSE_V33  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
out, place = Path(argv[0]).resolve(), argv[1]
seed = int(argv[2]) if len(argv) > 2 else 3
out.mkdir(parents=True, exist_ok=True)
record = COMPOSE_V33[place](seed)
print("COMPOSED", json.dumps(record), flush=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 480, 360
cam = bpy.data.objects.new("check_cam", bpy.data.cameras.new("check_cam"))
cam.data.lens = 18
scene.collection.objects.link(cam)
scene.camera = cam
for k, (az, dist, h) in enumerate(((0, 14, 6), (120, 18, 8), (240, 10, 3))):
    a = math.radians(az)
    cam.location = (math.cos(a) * dist, math.sin(a) * dist, h)
    cam.rotation_euler = (Vector((0, 0, 1)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(out / f"{place}_{seed}_{k}.png")
    bpy.ops.render.render(write_still=True)
print("DONE", flush=True)
