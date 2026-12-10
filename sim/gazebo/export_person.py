"""The shirt wearer as a Gazebo figure, step 1 of 2 (docs/SIM_PLAN.md phase 10, step 7): build one MPFB person in the
measured shirt with Blender 5.3, bake every material's colour into an image, key a walking cycle, and write glTF.
Step 2 (sim/gazebo/gltf_to_dae.py, Blender 4.2, which still has COLLADA export) turns that into the .dae Gazebo reads.

    blender -b --disable-autoexec --python sim/gazebo/export_person.py -- [--size 2048] [--frames 30]

The person is the one the camera-grid renders use (sim/shirt_render/env_grid.py): 1.70 m, the owner's shirt with the
photo textures and the fitted cut, MPFB khaki trousers, no hair. Colours are baked on the processor (diffuse colour, no
light) into a new UV map per object (smart projection), because the shirt's own look is a node set-up COLLADA cannot
carry. The walk is people.Person.walk() keyed over one cycle (--frames frames at 30 per second, in place: the Gazebo
trajectory moves the figure). The figure is turned to face +x (MPFB people face -y), as Gazebo actors walk along +x.

Output (git-ignored): sim/gazebo/models/person_shirt/gltf/person.gltf with its .bin and textures. Starts from Blender's
empty start-up scene; no scene file is opened or saved.
"""
import argparse
import math
import os
import sys
import time
from pathlib import Path

import bpy

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "sim" / "shirt_render"))
from people import Person  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--size", type=int, default=2048)
ap.add_argument("--frames", type=int, default=30, help="frames in one walking cycle (30 per second)")
ap.add_argument("--samples", type=int, default=4)
ap.add_argument("--threads", type=int, default=8)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
start = time.time()
OUT = REPO / "sim" / "gazebo" / "models" / "person_shirt"
(OUT / "gltf").mkdir(parents=True, exist_ok=True)
for ob in list(bpy.data.objects):
    bpy.data.objects.remove(ob, do_unlink=True)
scene = bpy.context.scene

MPFB_DATA = Path(os.environ["APPDATA"]) / "Blender Foundation" / "Blender" / "5.3" / "extensions" / ".user" / "blender_org" / "mpfb" / "data"
person = Person("shirt", {"height": 1.70, "gender": 0.5, "top": "target", "sleeves": "long", "skin": (150, 108, 84),
                          "hair": (22, 17, 14), "legs": (77, 72, 64), "shoes": (30, 30, 34),
                          "pants_asset": MPFB_DATA / "clothes" / "elvs_male_trouser" / "elvs_male_trouser.mhclo"})
person.restyle("target", shirt=(1.0, 1.0, 0.5))
person.walk(0.0, stride=0.0)
bpy.context.view_layer.update()
objs = [o for o in person.objects if not o.hide_render]
print(f"PERSON built: {[(o.name, len(o.data.polygons)) for o in objs]}, {time.time() - start:.1f} s", flush=True)

# ---------- bake each material's colour into a new UV map ----------
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = args.samples
scene.render.threads_mode, scene.render.threads = "FIXED", args.threads
scene.render.bake.use_pass_direct = scene.render.bake.use_pass_indirect = False
scene.render.bake.use_pass_color = True
baked = {}
for ob in objs:
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    render_uv = next((u for u in ob.data.uv_layers if u.active_render), None)
    bake_uv = ob.data.uv_layers.new(name="bake")
    ob.data.uv_layers.active = bake_uv
    if render_uv:
        render_uv.active_render = True              # the materials keep reading their own map; the bake writes into "bake"
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.003)
    bpy.ops.object.mode_set(mode="OBJECT")
    img = bpy.data.images.new(f"person_{ob.name}", args.size, args.size)
    copies = []
    for slot in ob.material_slots:
        mat = slot.material.copy()
        slot.material = mat
        node = mat.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = img
        for n in mat.node_tree.nodes:
            n.select = False
        node.select = True
        mat.node_tree.nodes.active = node
        copies.append(mat)
    t = time.time()
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, use_clear=True, margin=8)
    path = OUT / "gltf" / f"{img.name}.png"
    img.filepath_raw, img.file_format = str(path), "PNG"
    img.save()
    baked[ob.name] = path.name
    # one plain material reading the baked image through the "bake" map; the other UV maps go
    plain = bpy.data.materials.new(f"{ob.name}_baked")
    plain.use_nodes = True
    bsdf = next(n for n in plain.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    tex = plain.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    plain.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.9
    ob.data.materials.clear()
    ob.data.materials.append(plain)
    for u in [u for u in ob.data.uv_layers if u.name != "bake"]:
        ob.data.uv_layers.remove(u)
    ob.data.uv_layers["bake"].active = ob.data.uv_layers["bake"].active_render = True
    print(f"PERSON baked {ob.name} into {path.name}, {time.time() - t:.1f} s", flush=True)

# ---------- face +x, key one walking cycle ----------
rig = person.rig
rig.rotation_euler = (0, 0, math.radians(90))      # -y (MPFB's front) turned to +x
scene.render.fps = 30
scene.frame_start, scene.frame_end = 1, args.frames + 1
for f in range(args.frames + 1):
    person.walk(f / args.frames, stride=1.0)
    for pb in rig.pose.bones:
        pb.keyframe_insert("rotation_quaternion", frame=f + 1)
        pb.keyframe_insert("location", frame=f + 1)
rig.animation_data.action.name = "walking"
scene.frame_set(1)

for o in bpy.context.view_layer.objects:
    o.select_set(o == rig or o in objs)
bpy.context.view_layer.objects.active = rig
gltf = OUT / "gltf" / "person.gltf"
bpy.ops.export_scene.gltf(filepath=str(gltf), export_format="GLTF_SEPARATE", use_selection=True, export_animations=True,
                          export_skins=True, export_apply=False, export_yup=True, export_image_format="AUTO")
print(f"PERSON wrote {gltf} ({baked}) in {time.time() - start:.1f} s", flush=True)
