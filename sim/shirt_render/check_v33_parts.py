"""Look at the version 3.3 parts before they go into a batch: body states (poses.py) and worn things (accessories.py).

    blender --background --python check_v33_parts.py -- OUT_DIR [--gpu]

Builds the target on a plain ground under a sun, poses it in each state and dresses it in each accessory, and renders
small front, side and back views (Cycles, CPU unless --gpu) into OUT_DIR/sheet.png. Then, from the front, it renders the
identification pass with and without the strap and the backpack and prints how much of the shirt's print stays visible,
to show that a worn thing hides print in the label as it does in the picture.
"""
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import accessories  # noqa: E402
import env_common  # noqa: E402
import people  # noqa: E402
import poses  # noqa: E402

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = Path(argv[0]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
GPU = "--gpu" in argv

bpy.ops.wm.read_homefile(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU" if GPU else "CPU"
scene.cycles.samples = 24
scene.cycles.use_denoising = False
scene.render.resolution_x, scene.render.resolution_y = 240, 360
scene.view_settings.view_transform = "AgX"
world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.6, 0.75, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
scene.world = world
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 3.5
sun.rotation_euler = (math.radians(50), 0, math.radians(30))
scene.collection.objects.link(sun)
bpy.ops.mesh.primitive_plane_add(size=20)
ground = bpy.context.active_object
ground.data.materials.append(people.material("ground", (90, 110, 70), rough=0.95))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.lens = 50
scene.collection.objects.link(cam)
scene.camera = cam

rng = random.Random(7)
spec = {"height": 1.72, "gender": 0.5, "weight": 0.5, "top": "target", "sleeves": "long", "skin": (176, 128, 98),
        "hair": (46, 30, 22), "legs": (77, 72, 64), "shoes": (35, 36, 40)}
person = people.Person("t", spec)
library = __import__("json").loads((HERE / "out" / "mocap_poses.json").read_text())
stand = next(p for p in library["poses"] if p["kind"] == "stand")
joints = library["joints"]
for kind in accessories.KINDS:
    accessories.wear(person, kind, rng)
accessories.show(person, set())


def shoot(name, heading_cam, dist=4.2, height=1.3):
    person.stand_on_ground((0, 0), 0)
    a = math.radians(heading_cam)
    cam.location = (math.sin(a) * dist, -math.cos(a) * dist, height)
    direction = Vector((0, 0, 0.85)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    return OUT / f"{name}.png"


tiles = []
setups = [("walk", None, set()), ("stand", None, {"cap"}), ("crouch", "crouch", set()), ("bend", "bend", {"backpack"}),
          ("sit", "sit", {"beanie"}), ("kneel", "kneel", {"handbag"}), ("strap", None, {"strap"}),
          ("backpack", None, {"backpack", "cap"})]
for name, state, wear in setups:
    if state:
        person.mocap(poses.make(state, rng, stand["p"], joints), joints)
    elif name == "walk":
        person.mocap(next(p for p in library["poses"] if p["kind"] == "walk")["p"], joints)
    else:
        person.mocap(stand["p"], joints)
    accessories.show(person, wear)
    row = [shoot(f"{name}_{view}", h) for view, h in (("front", 0), ("side", 90), ("back", 180))]
    tiles.append(row)
accessories.show(person, set())

# identification pass from the front: visible print with and without the strap / backpack straps
person.mocap(stand["p"], joints)
person.stand_on_ground((0, 0), 0)
cam.location = (0, -4.2, 1.3)
cam.rotation_euler = (Vector((0, 0, 1.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
textures = people.TEXTURES
for wear in (set(), {"strap"}, {"backpack"}):
    accessories.show(person, wear)
    ids, area, printed = env_common.id_pass([(0, person)], OUT / f"id_{'_'.join(sorted(wear)) or 'none'}.png", textures)
    print("IDPASS", sorted(wear) or "none", "print-bearing", int(area.sum()), "print", int(printed.sum()), flush=True)
accessories.show(person, set())

# contact sheet
try:
    from PIL import Image
    ims = [[Image.open(p).convert("RGB") for p in row] for row in tiles]
    w, h = ims[0][0].size
    sheet = Image.new("RGB", (w * 3 * 2, h * ((len(ims) + 1) // 2)), (255, 255, 255))
    for k, row in enumerate(ims):
        for j, im in enumerate(row):
            sheet.paste(im, ((k % 2) * 3 * w + j * w, (k // 2) * h))
    sheet.save(OUT / "sheet.png")
except ImportError:
    pass
print("DONE", flush=True)
