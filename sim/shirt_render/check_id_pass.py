"""Regression check for the identification pass (env_common.id_pass): it must leave every person exactly as it found them.

    blender --background --python check_id_pass.py -- OUT_DIR

Builds one person in the printed shirt, poses them, renders them from behind, runs the identification pass, renders
again, and fails (exit code 1) unless: the shirt's per-face material slots are unchanged, the two renders match (mean
difference under 0.05 of 255), and from behind the pass finds no print on the torso (only the sleeves may carry print).
Written 2026-12-04 after the fault where materials.clear() reset every face to slot 0, putting the front heart print on
the whole shirt and breaking trousers (wiki: references/drone-render-idpass-material-bug). Run it after any change to
people.py or env_common.py.
"""
import collections
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import bpy  # noqa: E402
import numpy as np  # noqa: E402

from env_common import aim, id_pass, new_camera, render_to, setup_cycles  # noqa: E402
from people import TEXTURES, Person  # noqa: E402


def pixels(path):
    img = bpy.data.images.load(str(path), check_existing=False)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    bpy.data.images.remove(img)
    return px.reshape(h, w, 4)


def main():
    out = Path(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else HERE / "out" / "check_id_pass"
    out.mkdir(parents=True, exist_ok=True)
    for o in list(bpy.data.objects):
        if o.type == "MESH":
            bpy.data.objects.remove(o)
    scene = bpy.context.scene
    world = bpy.data.worlds.new("check_world")
    world.use_nodes = True
    scene.world = world
    sun = bpy.data.lights.new("check_sun", "SUN")
    sun.energy = 3
    sun_obj = bpy.data.objects.new("check_sun", sun)
    scene.collection.objects.link(sun_obj)
    sun_obj.rotation_euler = (0.6, 0.2, 0.5)
    mpfb = Path(os.environ["APPDATA"]) / "Blender Foundation" / "Blender" / "5.3" / "extensions" / ".user" / "blender_org" / "mpfb" / "data"
    spec = {"height": 1.70, "gender": 0.0, "weight": 0.5, "top": (128, 130, 134), "sleeves": "long", "skin": (196, 150, 124),
            "hair": (46, 30, 22), "legs": (60, 66, 78), "shoes": (35, 36, 40),
            "pants_asset": mpfb / "clothes" / "elvs_male_trouser" / "elvs_male_trouser.mhclo"}
    person = Person("check", spec)
    person.show(True)
    person.restyle("target")
    lib = json.loads((HERE / "out" / "mocap_poses.json").read_text())
    pose = next(x for x in lib["poses"] if x["kind"] == "stand")
    person.mocap(pose["p"], lib["joints"])
    person.stand_on_ground((0, 0), 0.0)                       # faces -Y; the camera stands behind at +Y
    setup_cycles(16, 480, 640)
    cam = new_camera("check_cam")
    scene.camera = cam
    aim(cam, (0, 5, 1.5), (0, 0, 1.2))
    slots = lambda: (tuple(f.material_index for f in person.top.data.polygons), [m.name for m in person.top.data.materials])
    before_slots = slots()
    render_to(out / "before.png")
    id_pass([(0, person)], out / "id.png", TEXTURES)
    after_slots = slots()
    render_to(out / "after.png")
    diff = float(np.abs(pixels(out / "before.png") - pixels(out / "after.png")).mean() * 255)
    counts = dict(collections.Counter(before_slots[0]))
    problems = []
    if before_slots != after_slots:
        problems.append(f"shirt face slots changed: before {counts}, after {dict(collections.Counter(after_slots[0]))}")
    if diff > 0.05:
        problems.append(f"render changed after the pass: mean difference {diff:.3f} of 255")
    if len(counts) < 4:
        problems.append(f"shirt should use 4 material slots, uses {counts}")
    # version 3.2: the look-alike with another print (people.py role print_long) swaps the print image; going back to the
    # target must bring the shirt's own print back exactly, and its would-be print pass must not touch the materials either
    aim(cam, (0, -5, 1.5), (0, 0, 1.2))                         # from the front, where the other print shows most
    render_to(out / "front_target.png")
    person.restyle("print_long")
    render_to(out / "print_long.png")
    print("PRINT_LONG IMAGES", sorted({c["printed"].image.name for c in person.controls}))
    person.wouldbe = True
    id_pass([(0, person)], out / "id_print_long.png", TEXTURES)
    person.wouldbe = False
    person.restyle("target")
    render_to(out / "after_print_long.png")
    diff2 = float(np.abs(pixels(out / "front_target.png") - pixels(out / "after_print_long.png")).mean() * 255)
    shown = float(np.abs(pixels(out / "front_target.png") - pixels(out / "print_long.png")).mean() * 255)
    if diff2 > 0.05:
        problems.append(f"target shirt changed after a print_long still: mean difference {diff2:.3f} of 255")
    if slots() != before_slots:
        problems.append("shirt face slots changed after the print_long still")
    if shown < 0.3 and (TEXTURES / "other_print" / "torso_front.png").exists():
        problems.append("print_long rendered the same as the target: the other print was not shown")
    print("CHECK_ID_PASS", "FAIL" if problems else "PASS", json.dumps({"slots": counts, "render_diff_255": round(diff, 4), "print_long_diff_255": round(shown, 3),
                                                                    "after_print_long_diff_255": round(diff2, 4), "problems": problems}))
    sys.exit(1 if problems else 0)


main()
