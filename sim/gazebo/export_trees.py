"""Export trees from a Blender scene as Gazebo models: OBJ meshes with their colours baked into image textures
(docs/SIM_PLAN.md phase 10, step 3).

    blender -b --disable-autoexec sim/environments/<scene>/scene.blend --python sim/gazebo/export_trees.py -- \
        --object NAME --model tree_<name> [--size 1024] [--decimate 1.0] [--samples 4] [--threads 8]

The object is taken as the render shows it (modifiers and geometry nodes applied, render density), turned and scaled as
in the scene, with the model's origin at the trunk's foot. --drop leaves out the
faces of matching materials (the leaf cards, for a bare-branch winter tree). The tree gets one new UV layout (smart
projection: the scene's own maps overlap, leaf cards sharing one image region) and one RGBA texture: the colour from
Cycles' diffuse colour pass (on the processor, no light), the alpha from a second bake of each material's alpha (leaf
cards; 1 for bark). The OBJ, its MTL and the PNG go to sim/gazebo/models/<model>/meshes/ (git-ignored: they come from
third-party scenes), with a model.sdf whose collisions are a trunk and a crown cylinder measured from the mesh.
Nothing is saved to the
scene: the .blend file is never written.
"""
import argparse
import json
import math
import re
import sys
import time
from pathlib import Path

import bpy
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "sim" / "shirt_render"))
from env_common import match_render  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--object", required=True)
ap.add_argument("--model", required=True, help="folder name under sim/gazebo/models, e.g. tree_birch")
ap.add_argument("--size", type=int, default=1024, help="baked texture size in pixels")
ap.add_argument("--decimate", type=float, default=1.0, help="keep this share of the faces (1 = all)")
ap.add_argument("--samples", type=int, default=4)
ap.add_argument("--threads", type=int, default=8)
ap.add_argument("--no-match", action="store_true", help="do not switch geometry nodes to render density")
ap.add_argument("--drop", default="", help="leave out faces whose material name matches this pattern (a bare-branch tree)")
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

start = time.time()
scene = bpy.context.scene
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
if not args.no_match:
    match_render()
bpy.context.view_layer.update()
src = bpy.data.objects[args.object]
dg = bpy.context.evaluated_depsgraph_get()
mesh = bpy.data.meshes.new_from_object(src.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
m = src.matrix_world.copy()
m.translation = (0, 0, 0)
mesh.transform(m)                                    # turned and scaled as in the scene
# the model's origin: the trunk's centre (points 0.2 to 1.2 m above the lowest point) at the foot, so a copy places the
# model at a layout tree's trunk and base height
_co = np.empty(len(mesh.vertices) * 3, dtype=np.float64)
mesh.vertices.foreach_get("co", _co)
_co = _co.reshape(-1, 3)
_z0 = float(_co[:, 2].min())
if -2.0 <= _z0 <= 0.01:                               # as scene_layout.py: an origin just above the lowest point is the
    _z0 = 0.0                                          # ground line (trees made for planting have roots below it)
_band = _co[(_co[:, 2] >= _z0 + 0.2) & (_co[:, 2] < _z0 + 1.2)]
_cx, _cy = (np.median(_band[:, :2], axis=0) if len(_band) else np.median(_co[:, :2], axis=0))
from mathutils import Matrix  # noqa: E402
mesh.transform(Matrix.Translation((-float(_cx), -float(_cy), -_z0)))
SHIFT = [round(-float(_cx), 3), round(-float(_cy), 3), round(-_z0, 3)]
ob = bpy.data.objects.new(args.model, mesh)
scene.collection.objects.link(ob)
for o in bpy.context.view_layer.objects:
    o.select_set(False)
ob.select_set(True)
bpy.context.view_layer.objects.active = ob
faces_in = len(mesh.polygons)
print(f"EXPORT {args.object}: {len(mesh.vertices)} vertices, {faces_in} faces, {len(mesh.materials)} materials, "
      f"uv {[u.name for u in mesh.uv_layers]}, {time.time() - start:.1f} s", flush=True)

folder = REPO / "sim" / "gazebo" / "models" / args.model
(folder / "meshes").mkdir(parents=True, exist_ok=True)
used = sorted({p.material_index for p in mesh.polygons})
mats = [mesh.materials[k] if k < len(mesh.materials) else None for k in used]
drop = [k for k, mat in zip(used, mats) if mat and args.drop and re.search(args.drop, mat.name)]
if drop:                                              # e.g. the leaf cards, for a bare-branch winter tree
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in drop], context="FACES")
    bm.to_mesh(mesh)
    bm.free()
    print(f"EXPORT left out the faces of {[mesh.materials[k].name for k in drop]}: {len(mesh.polygons)} faces left", flush=True)
    used = sorted({p.material_index for p in mesh.polygons})
    mats = [mesh.materials[k] for k in used]
if args.decimate < 1.0:
    mod = ob.modifiers.new("decimate", "DECIMATE")
    mod.ratio = args.decimate
    bpy.ops.object.modifier_apply(modifier=mod.name)
    print(f"EXPORT decimated to {len(ob.data.polygons)} faces", flush=True)
mesh = ob.data

# one new UV layout for the whole tree (the scene's own maps overlap: leaf cards share one image region), baked into one
# RGBA image: the colour from the diffuse colour pass, the alpha from a second bake of each material's alpha (1 for bark)
render_uv = next((u for u in mesh.uv_layers if u.active_render), None)
bake_uv = mesh.uv_layers.new(name="bake")
mesh.uv_layers.active = bake_uv
if render_uv:
    render_uv.active_render = True                    # the materials keep reading their own maps while baking
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.reveal()                                 # faces hidden in the scene's mesh would keep their old UVs
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0)   # thousands of leaf-card islands: no margin
                                                                              # between them (the bake adds 2 pixels)
bpy.ops.object.mode_set(mode="OBJECT")

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = args.samples
scene.render.threads_mode, scene.render.threads = "FIXED", args.threads
scene.render.bake.use_pass_direct = scene.render.bake.use_pass_indirect = False
scene.render.bake.use_pass_color = True
scene.render.bake.margin = 4

old_index = np.empty(len(mesh.polygons), dtype=np.int32)
mesh.polygons.foreach_get("material_index", old_index)          # read before the slots are cleared
mesh.materials.clear()
for k, mat in enumerate(mats):                        # copies, so the scene's own materials are never changed
    mesh.materials.append(mat.copy() if mat else bpy.data.materials.new(f"plain_{k}"))
lookup = np.zeros(max(used) + 1, dtype=np.int32)
lookup[used] = np.arange(len(used))
mesh.polygons.foreach_set("material_index", lookup[old_index])


def safe(name):
    return "".join(c if c.isalnum() else "_" for c in name)


def output_of(mat):
    outs = [n for n in mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output] or \
           [n for n in mat.node_tree.nodes if n.type == "OUTPUT_MATERIAL"]
    return outs[0] if outs else None


def alpha_source(mat):
    """The socket feeding a Principled BSDF's Alpha (or a Mix Shader's factor with a Transparent BSDF), else None."""
    for n in mat.node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED" and n.inputs["Alpha"].is_linked:
            return n.inputs["Alpha"].links[0].from_socket
    for n in mat.node_tree.nodes:
        if n.type == "MIX_SHADER" and n.inputs[0].is_linked:
            for k, sock in ((1, n.inputs[1]), (2, n.inputs[2])):
                if sock.is_linked and sock.links[0].from_node.type == "BSDF_TRANSPARENT":
                    fac = n.inputs[0].links[0].from_socket
                    if k == 2:                        # factor 1 means transparent: alpha is 1 - factor
                        inv = mat.node_tree.nodes.new("ShaderNodeMath")
                        inv.operation = "SUBTRACT"
                        inv.inputs[0].default_value = 1.0
                        mat.node_tree.links.new(fac, inv.inputs[1])
                        return inv.outputs[0]
                    return fac
    return None


def target(mat, img):
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    node.image = img
    for n in mat.node_tree.nodes:
        n.select = False
    node.select = True
    mat.node_tree.nodes.active = node


colour = bpy.data.images.new(f"{args.model}_colour", args.size, args.size, alpha=True)
for mat in mesh.materials:
    mat.use_nodes = True
    target(mat, colour)
t = time.time()
bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, use_clear=True, margin=2, uv_layer="bake")
print(f"EXPORT colour baked ({len(mesh.materials)} materials), {time.time() - t:.1f} s", flush=True)

alpha = bpy.data.images.new(f"{args.model}_alpha", args.size, args.size, alpha=False)
with_alpha = []
for k, mat in enumerate(mesh.materials):
    src_socket, out = alpha_source(mat), output_of(mat)
    em = mat.node_tree.nodes.new("ShaderNodeEmission")
    if src_socket is not None:
        mat.node_tree.links.new(src_socket, em.inputs["Color"])
        with_alpha.append(mat.name)
    else:
        em.inputs["Color"].default_value = (1, 1, 1, 1)
    if out is not None:
        mat.node_tree.links.new(em.outputs[0], out.inputs["Surface"])
    target(mat, alpha)
t = time.time()
bpy.ops.object.bake(type="EMIT", use_clear=True, margin=2, uv_layer="bake")
print(f"EXPORT alpha baked (from {with_alpha}), {time.time() - t:.1f} s", flush=True)

px = np.empty(args.size * args.size * 4, dtype=np.float32)
colour.pixels.foreach_get(px)
px = px.reshape(-1, 4)
a = np.empty(args.size * args.size * 4, dtype=np.float32)
alpha.pixels.foreach_get(a)
px[:, 3] = np.clip(a.reshape(-1, 4)[:, 0], 0, 1)
print(f"EXPORT texture: {float((px[:, :3].max(axis=1) > 0.02).mean()):.3f} of the pixels have colour, "
      f"{float((px[:, 3] > 0.5).mean()):.3f} are opaque", flush=True)
colour.pixels.foreach_set(px.ravel())
path = folder / "meshes" / f"{args.model}.png"
colour.filepath_raw, colour.file_format = str(path), "PNG"
colour.save()
files = [path.name]
plain = bpy.data.materials.new(args.model)
plain.use_nodes = True
bsdf = next(n for n in plain.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
tex = plain.node_tree.nodes.new("ShaderNodeTexImage")
tex.image = colour
plain.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
if with_alpha:
    plain.node_tree.links.new(tex.outputs["Alpha"], bsdf.inputs["Alpha"])
bsdf.inputs["Roughness"].default_value = 1.0
mesh.materials.clear()
mesh.materials.append(plain)
for u in [u for u in mesh.uv_layers if u.name != "bake"]:
    mesh.uv_layers.remove(u)
mesh.uv_layers["bake"].active = mesh.uv_layers["bake"].active_render = True
images, alpha_imgs = [colour], ({0: alpha} if with_alpha else {})

obj_path = folder / "meshes" / f"{args.model}.obj"
bpy.ops.wm.obj_export(filepath=str(obj_path), export_selected_objects=True, apply_modifiers=True, export_uv=True,
                      export_normals=True, export_materials=True, path_mode="STRIP", forward_axis="Y", up_axis="Z",
                      export_triangulated_mesh=True)

# ---------- collisions: a trunk cylinder up to the lowest branch, a crown cylinder above it ----------
co = np.empty(len(ob.data.vertices) * 3, dtype=np.float64)
ob.data.vertices.foreach_get("co", co)
v = co.reshape(-1, 3)
top = float(v[:, 2].max())
band = v[(v[:, 2] >= 0.2) & (v[:, 2] < 1.2)]
cx, cy = (np.median(band[:, :2], axis=0) if len(band) else (0.0, 0.0))
trunk_r = float(np.hypot(band[:, 0] - cx, band[:, 1] - cy).max()) + 0.05 if len(band) else 0.2
lowest = None
for z in np.arange(0.5, top, 0.5):
    part = v[(v[:, 2] >= z) & (v[:, 2] < z + 0.5)]
    if len(part) and np.hypot(part[:, 0] - cx, part[:, 1] - cy).max() > trunk_r + 0.3:
        lowest = float(z)
        break
lowest = lowest if lowest is not None else top
crown = v[v[:, 2] >= lowest]
crown_r = float(np.hypot(crown[:, 0] - cx, crown[:, 1] - cy).max()) if len(crown) else trunk_r
info = {"model": args.model, "scene": Path(bpy.data.filepath).parent.name, "object": args.object, "made": time.strftime("%Y-%m-%d %H:%M"),
        "blender": bpy.app.version_string, "shift_from_object_origin": SHIFT, "faces_in_scene": faces_in, "faces_exported": len(ob.data.polygons),
        "triangles_exported": sum(len(p.vertices) - 2 for p in ob.data.polygons), "materials_baked": len(mats),
        "alpha_from": with_alpha, "dropped": args.drop or None, "texture_size": args.size, "textures": files, "height": round(top, 2),
        "trunk": {"x": round(float(cx), 3), "y": round(float(cy), 3), "radius": round(trunk_r, 3)},
        "lowest_branch": round(lowest, 2), "crown_radius": round(crown_r, 2)}
# Gazebo ignores the MTL's map_d (leaf cards drew as black squares, 2026-12-09); a PBR albedo map with an alpha channel on a
# double-sided material is drawn with the cards cut out
mesh_xml = (f"<geometry><mesh><uri>model://{args.model}/meshes/{args.model}.obj</uri></mesh></geometry>"
            f"<material><double_sided>true</double_sided><diffuse>1 1 1 1</diffuse><ambient>1 1 1 1</ambient><specular>0 0 0 1</specular>"
            f"<pbr><metal><albedo_map>model://{args.model}/meshes/{args.model}.png</albedo_map><roughness>1</roughness>"
            f"<metalness>0</metalness></metal></pbr></material>")
(folder / "model.config").write_text(f'<?xml version="1.0"?>\n<model><name>{args.model}</name><version>1.0</version><sdf version="1.9">model.sdf</sdf>'
                                     f"<description>Exported by sim/gazebo/export_trees.py from {info['scene']} / {args.object}; not in git</description></model>\n",
                                     encoding="utf-8")
(folder / "model.sdf").write_text(f"""<?xml version="1.0"?>
<sdf version="1.9"><model name="{args.model}"><static>true</static><link name="link">
  <collision name="trunk"><pose>{cx:.3f} {cy:.3f} {lowest / 2:.3f} 0 0 0</pose><geometry><cylinder><radius>{trunk_r:.3f}</radius><length>{lowest:.3f}</length></cylinder></geometry></collision>
  <collision name="crown"><pose>{cx:.3f} {cy:.3f} {(lowest + top) / 2:.3f} 0 0 0</pose><geometry><cylinder><radius>{crown_r:.3f}</radius><length>{max(top - lowest, 0.1):.3f}</length></cylinder></geometry></collision>
  <visual name="visual">{mesh_xml}</visual>
</link></model></sdf>
""", encoding="utf-8")
(folder / "export.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
print("EXPORT " + json.dumps(info), flush=True)
print(f"EXPORT wrote {folder} in {time.time() - start:.1f} s", flush=True)
