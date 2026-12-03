"""Time one view of a scene under different render settings, to see what makes it slow.

    blender --background --disable-autoexec ../environments/<name>/scene.blend --python time_env.py
"""
import json
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from env_common import aim, new_camera, render_to, setup_cycles  # noqa: E402

folder = Path(bpy.data.filepath).parent / "test"
shot = json.loads((folder / "meta.json").read_text())["images"][-1]
scene = bpy.context.scene
setup_cycles(32, 1280, 720)
cam = new_camera("time_cam")
scene.camera = cam
focus = Vector(shot["focus"])
aim(cam, shot["camera"], focus + Vector((0, 0, 1)))
c = scene.cycles
original = {"max_bounces": c.max_bounces, "transparent_max_bounces": c.transparent_max_bounces}
VARIANTS = [("as the file has it", {}), ("16 samples", {"samples": 16}), ("4 light bounces", {"max_bounces": 4}),
            ("transparent bounces 3", {"transparent_max_bounces": 3}),
            ("both, 16 samples", {"max_bounces": 4, "transparent_max_bounces": 3, "samples": 16})]
render_to(folder / "time.png")                      # warm up: loading and building are not counted
reference = None
for label, change in VARIANTS:
    c.samples = 32
    for key, value in {**original, **change}.items():
        setattr(c, key, value)
    nudge = len(label) % 7 * 0.001                   # force a fresh render of the same view
    aim(cam, shot["camera"], focus + Vector((0, nudge, 1)))
    start = time.time()
    render_to(folder / "time.png")
    seconds = time.time() - start
    image = bpy.data.images.load(str(folder / "time.png"))
    pixels = np.empty(image.size[0] * image.size[1] * 4, dtype=np.float32)
    image.pixels.foreach_get(pixels)
    bpy.data.images.remove(image)
    reference = pixels if reference is None else reference
    print("TIME", json.dumps({"variant": label, "seconds": round(seconds, 1), "mean_change": round(float(np.abs(pixels - reference).mean()), 4),
                              "brightness": round(float(pixels.reshape(-1, 4)[:, :3].mean()), 3)}), flush=True)
print("FILE SETTINGS", original, "samples forced to 32")
