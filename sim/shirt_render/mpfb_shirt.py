"""Put the shirt on an MPFB human and render it (Blender 5.3 + MPFB 2.0.18).

Run after prep_shirt.py and make_textures.py:
    blender --background --python mpfb_shirt.py

The shirt is the body's own torso and arm surface, cut with flat planes at the collar,
hem and cuffs (clean edges), loosened to an oversized fit, with rib bands on the cuts.
Sizes are inferred for a size L, not measured.
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Vector, noise
from bl_ext.blender_org.mpfb.services.humanservice import HumanService

OUT = Path(__file__).resolve().parent / "out"
PERSON_M = 1.78            # assumed height of the wearer
HEM_SHARE = 0.47           # hem height over body height, read from the product back photo
HEM_A, HEM_B = 0.215, 0.150   # half width and half depth of the loose body of the shirt
FLAT_HALF, TEX_LENGTH = 0.31, 0.85   # must match make_textures.py

bpy.ops.wm.read_homefile(use_empty=True)
scene = bpy.context.scene
body = HumanService.create_human(macro_detail_dict={
    "gender": 1.0, "age": 0.45, "muscle": 0.5, "weight": 0.5, "proportions": 0.5, "height": 0.55,
    "cupsize": 0.5, "firmness": 0.5, "race": {"asian": 0.33, "caucasian": 0.34, "african": 0.33}})
rig = HumanService.add_builtin_rig(body, "default")
bpy.context.view_layer.update()

dg = bpy.context.evaluated_depsgraph_get()
for mod in body.modifiers:
    mod.show_viewport = mod.type != "MASK"
names = [g.name for g in body.vertex_groups]
bones = set(rig.data.bones.keys())
mesh = bpy.data.meshes.new_from_object(body.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
body_group = names.index("body")
keep, bone_of = [], []
for v in mesh.vertices:
    weights = {names[g.group]: g.weight for g in v.groups if g.group < len(names)}
    keep.append(body_group in [g.group for g in v.groups])
    mine = {k: w for k, w in weights.items() if k in bones}
    bone_of.append(max(mine, key=mine.get) if mine else "")

zs = [v.co.z for v, k in zip(mesh.vertices, keep) if k]
foot, k = min(zs), PERSON_M / (max(zs) - min(zs))


def place(p):
    return Vector((p.x * k, p.y * k, (p.z - foot) * k))


for v in mesh.vertices:
    v.co = place(v.co)


def joint(name):
    return place(rig.matrix_world @ rig.data.bones[name].head_local)


arms = {s: (joint(f"upperarm01.{s}"), joint(f"wrist.{s}")) for s in "LR"}
elbows = {s: joint(f"lowerarm01.{s}") for s in "LR"}
neck = joint("neck01")
collar_front, collar_back = neck.z - 0.030, neck.z + 0.022
hem_z = HEM_SHARE * PERSON_M
split_z = joint("upperleg01.L").z + 0.015      # below this the shirt hangs as a tube, not round the legs


def along_arm(co, s):
    """(t from shoulder 0 to wrist 1, nearest point on the arm's two bones, bone direction)"""
    shoulder, wrist = arms[s]
    elbow = elbows[s]
    upper, lower = (elbow - shoulder).length, (wrist - elbow).length
    best = None
    for start, end, before, length, lo, hi in ((shoulder, elbow, 0.0, upper, -0.3, 1.0),
                                               (elbow, wrist, upper, lower, 0.0, 1.3)):
        seg = end - start
        f = min(max((co - start).dot(seg) / seg.length_squared, lo), hi)
        point = start + seg * f
        d = (co - point).length
        if best is None or d < best[0]:
            best = (d, (before + f * length) / (upper + lower), point, seg.normalized())
    return best[1], best[2], best[3]

ARM = ("upperarm", "lowerarm", "wrist")
TORSO = ("spine", "clavicle", "shoulder", "breast", "root", "pelvis", "upperleg", "neck")


def linear(rgb):
    return tuple((c / 255 / 12.92) if c / 255 <= 0.04045 else (((c / 255) + 0.055) / 1.055) ** 2.4 for c in rgb)


def material(name, rgb=None, image=None, rough=0.9, weave=0.0, sheen=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.08
    bsdf.inputs["Sheen Weight"].default_value = sheen
    bsdf.inputs["Sheen Tint"].default_value = (*linear((90, 120, 190)), 1)
    if image:
        tex = nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(image))
        tex.extension = "REPEAT" if "sleeve" in name else "EXTEND"
        links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (*linear(rgb), 1)
    if weave:        # the looped face of the knit, only visible close up
        coord, grain, bump = (nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeTexNoise", "ShaderNodeBump"))
        grain.inputs["Scale"].default_value = 420
        bump.inputs["Strength"].default_value = weave
        bump.inputs["Distance"].default_value = 0.002
        links.new(coord.outputs["Object"], grain.inputs["Vector"])
        links.new(grain.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


knit = dict(rough=0.95, weave=0.5, sheen=0.12)
shirt_mats = [material("torso_front", image=OUT / "torso_front.png", **knit),
              material("torso_back", image=OUT / "torso_back.png", **knit),
              material("sleeve_L", image=OUT / "sleeve_L.png", **knit),
              material("sleeve_R", image=OUT / "sleeve_R.png", **knit)]
rib = material("rib", (13, 40, 100), **knit)
body_mats = [material("skin", (150, 104, 82), rough=0.55), material("jeans", (60, 66, 78), weave=0.6),
             material("shoes", (35, 36, 40), rough=0.6)]


def load(select):
    bm = bmesh.new()
    bm.from_mesh(mesh)
    ids = bm.verts.layers.int.new("orig")
    for i, v in enumerate(bm.verts):
        v[ids] = i
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not (keep[v[ids]] and select(v[ids]))], context="VERTS")
    return bm, ids


def side_of(v, ids):
    """'L' or 'R' for an arm vertex, '' for the torso."""
    name = bone_of[v[ids]]
    return name[-1] if name.startswith(ARM) else ""


def cut(bm, faces, point, normal):
    geom = list({v for f in faces for v in f.verts}) + list({e for f in faces for e in f.edges}) + faces
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=point, plane_no=normal, clear_outer=True, dist=1e-5)


# ---------- the shirt ----------
bm, ids = load(lambda i: bone_of[i].startswith(ARM)
               or (bone_of[i].startswith(TORSO) and mesh.vertices[i].co.z > split_z - 0.1))
arm_layer = bm.faces.layers.int.new("arm")          # 0 torso, 1 left, 2 right
for f in bm.faces:
    sides = [side_of(v, ids) for v in f.verts]
    major = max(set(sides), key=sides.count)
    f[arm_layer] = {"": 0, "L": 1, "R": 2}[major]

# cuffs
for number, s in ((1, "L"), (2, "R")):
    wrist = arms[s][1]
    along = (wrist - elbows[s]).normalized()
    near_cuff = [f for f in bm.faces if f[arm_layer] == number and along_arm(f.calc_center_median(), s)[0] > 0.75]
    cut(bm, near_cuff, elbows[s].lerp(wrist, 0.91), along)
# bottom of the body part
cut(bm, [f for f in bm.faces if f[arm_layer] == 0], Vector((0, 0, split_z)), Vector((0, 0, -1)))
# collar: a plane tilted down toward the front, limited to the neck area
near_neck = [f for f in bm.faces if abs(f.calc_center_median().x) < 0.16 and f.calc_center_median().z > collar_front - 0.07]
slope = (collar_back - collar_front) / 0.13
cut(bm, near_neck, Vector((0, neck.y, (collar_front + collar_back) / 2)), Vector((0, -slope, 1)).normalized())
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True, smooth=0.6)

inner = [v for v in bm.verts if not v.is_boundary]
torso_inner = [v for v in inner if all(f[arm_layer] == 0 for f in v.link_faces)]
for round_ in range(22):                             # remove the anatomy under the cloth
    bmesh.ops.smooth_vert(bm, verts=inner if round_ < 6 else torso_inner, factor=0.5,
                          use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.normal_update()
for v in bm.verts:
    v.co += v.normal * 0.014


def ramp(x, lo, hi):
    return min(max((x - lo) / (hi - lo), 0.0), 1.0)


def vertex_arm(v):
    flags = [f[arm_layer] for f in v.link_faces]
    return max(set(flags), key=flags.count) if flags else 0


torso_y = sum(v.co.y for v in bm.verts if vertex_arm(v) == 0) / max(1, sum(vertex_arm(v) == 0 for v in bm.verts))
for v in bm.verts:
    number = vertex_arm(v)
    if number == 0:                                  # hang the body loosely from the chest down
        w = ramp(neck.z - v.co.z, 0.17, 0.34)
        rx, ry = v.co.x / HEM_A, (v.co.y - torso_y) / HEM_B
        rho = math.hypot(rx, ry)
        if 0.3 < rho < 1.0:
            grow = 1 + (1 / rho - 1) * w * 0.92
            v.co.x *= grow
            v.co.y = torso_y + (v.co.y - torso_y) * grow
    else:                                            # wide sleeves that gather at the cuff
        t, centre, _ = along_arm(v.co, "L" if number == 1 else "R")
        radial = v.co - centre
        want = (0.076 - 0.020 * ramp(t, 0.35, 0.8)) - 0.016 * ramp(t, 0.84, 0.95)
        w = ramp(t, 0.08, 0.28)
        if radial.length and radial.length < want:
            v.co = centre + radial * (1 + (want / radial.length - 1) * w)
# hang a straight tube from the hips down to the hem
ring = [e for e in bm.edges if e.is_boundary and e.link_faces[0][arm_layer] == 0
        and all(abs(v.co.z - split_z) < 0.03 for v in e.verts)]
start_of = {v: v.co.copy() for e in ring for v in e.verts}
STEPS = 12
for step in range(1, STEPS + 1):
    old = list({v for e in ring for v in e.verts})
    made = bmesh.ops.extrude_edge_only(bm, edges=ring)["geom"]
    new_verts = [g for g in made if isinstance(g, bmesh.types.BMVert)]
    fresh = set(new_verts)
    ring = [g for g in made if isinstance(g, bmesh.types.BMEdge) and all(v in fresh for v in g.verts)]
    parent = {}
    for v in new_verts:
        parent[v] = next(e.other_vert(v) for e in v.link_edges if e.other_vert(v) not in fresh)
    f = step / STEPS
    for v in new_verts:
        start = start_of[parent[v]]
        rho = math.hypot(start.x / HEM_A, (start.y - torso_y) / HEM_B) or 1.0
        target = Vector((start.x / rho * 1.02, torso_y + (start.y - torso_y) / rho * 1.02))
        xy = start.xy.lerp(target, min(1.0, f * 1.6))
        v.co = (xy.x, xy.y, split_z + (hem_z - split_z) * f)
        start_of[v] = start
    for g in made:
        if isinstance(g, bmesh.types.BMFace):
            g[arm_layer] = 0
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bm.normal_update()
for v in bm.verts:                                   # broad soft folds of a mid-weight knit
    if not v.is_boundary:
        fold = noise.noise(Vector((v.co.x * 13, v.co.y * 13, v.co.z * 7)))
        gather = 1.0 + 1.2 * ramp(hem_z + 0.2 - v.co.z, 0.0, 0.2)
        v.co += v.normal * fold * 0.0055 * gather
bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=0.35,
                      use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.normal_update()

elbow_zone = [v for v in bm.verts if not v.is_boundary and any(f[arm_layer] for f in v.link_faces)
              and 0.36 < along_arm(v.co, "L" if v.co.x > 0 else "R")[0] < 0.66]
for _ in range(10):                                  # no crease where the two arm bones meet
    bmesh.ops.smooth_vert(bm, verts=elbow_zone, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.normal_update()
uv = bm.loops.layers.uv.verify()
for f in bm.faces:
    f.smooth = True
    number = f[arm_layer]
    c = f.calc_center_median()
    if number == 0:
        front = c.y < torso_y
        f.material_index = 0 if front else 1
        for loop in f.loops:
            co = loop.vert.co
            theta = math.atan2(co.x / HEM_A, (torso_y - co.y if front else co.y - torso_y) / HEM_B)
            x = theta / (math.pi / 2) * FLAT_HALF * (1 if front else -1)     # wraps round the body
            loop[uv].uv = (0.5 + x / (2 * FLAT_HALF), 1 - (collar_front - co.z) / TEX_LENGTH)
    else:
        s = "L" if number == 1 else "R"
        f.material_index = 2 if s == "L" else 3
        turn = 1 if s == "L" else -1
        us = []
        for loop in f.loops:
            t, centre, unit = along_arm(loop.vert.co, s)
            ahead = Vector((0, -1, 0)) - unit * Vector((0, -1, 0)).dot(unit)
            ahead.normalize()
            outward = unit.cross(ahead)
            if outward.x * turn < 0:
                outward.negate()
            radial = loop.vert.co - centre
            phi = math.atan2(radial.dot(outward), radial.dot(ahead))
            us.append([0.5 + turn * phi / (2 * math.pi), min(max(1 - t, 0.002), 0.998)])
        if max(u for u, _ in us) - min(u for u, _ in us) > 0.5:          # face straddles the seam
            for item in us:
                if item[0] < 0.5:
                    item[0] += 1
        for loop, item in zip(f.loops, us):
            loop[uv].uv = item

# ordered outlines of the cuts, for the rib bands
edges = {e for e in bm.edges if e.is_boundary}
loops = []
while edges:
    e = edges.pop()
    chain = [e.verts[0], e.verts[1]]
    while True:
        nxt = next((x for x in chain[-1].link_edges if x in edges), None)
        if nxt is None:
            break
        edges.discard(nxt)
        chain.append(nxt.other_vert(chain[-1]))
    if len(chain) > 12:
        loops.append([v.co.copy() for v in chain])
shirt_mesh = bpy.data.meshes.new("shirt")
bm.to_mesh(shirt_mesh)
bm.free()
for m in shirt_mats:
    shirt_mesh.materials.append(m)
root = bpy.data.objects.new("person", None)
scene.collection.objects.link(root)


def attach(obj):
    scene.collection.objects.link(obj)
    obj.parent = root
    return obj


attach(bpy.data.objects.new("shirt", shirt_mesh))
for n, points in enumerate(loops):
    curve = bpy.data.curves.new(f"band{n}", "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution = "3D", 0.0085, 3
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for i, p in enumerate(points):
        spline.points[i].co = (*p, 1)
    spline.use_cyclic_u = (points[0] - points[-1]).length < 0.06
    curve.materials.append(rib)
    attach(bpy.data.objects.new(f"band{n}", curve))
print("BANDS", len(loops), [len(p) for p in loops])

# ---------- skin, jeans and shoes ----------
bm, ids = load(lambda i: not (bone_of[i].startswith(("upperarm", "lowerarm"))
                              and along_arm(mesh.vertices[i].co, bone_of[i][-1])[0] < 0.82))
bm.normal_update()
moves = []
for v in bm.verts:
    name, z = bone_of[v[ids]], v.co.z
    if name.startswith(("upperarm", "lowerarm", "spine", "breast", "clavicle", "shoulder", "root", "pelvis")) \
            and hem_z + 0.02 < z < collar_front - 0.03:
        moves.append((v, -0.010))                    # tuck the covered skin under the cloth
    elif name.startswith(("upperleg", "lowerleg", "pelvis", "root")) and z <= hem_z + 0.02:
        moves.append((v, 0.014 if z > 0.1 else 0.0))  # looser trousers
    elif name.startswith(("foot", "toe")):
        moves.append((v, 0.012))
for v, d in moves:
    v.co += v.normal * d
for f in bm.faces:
    name = [bone_of[v[ids]] for v in f.verts]
    z = f.calc_center_median().z
    if z < 0.095:
        f.material_index = 2
    elif z < hem_z + 0.06 and any(n.startswith(("upperleg", "lowerleg", "pelvis", "root", "spine", "foot")) for n in name):
        f.material_index = 1
    else:
        f.material_index = 0
    f.smooth = True
under = bpy.data.meshes.new("under")
bm.to_mesh(under)
bm.free()
for m in body_mats:
    under.materials.append(m)
attach(bpy.data.objects.new("under", under))

# short hair: the scalp pushed out a little
head_top = PERSON_M
bm, ids = load(lambda i: bone_of[i].startswith(("head", "oculi", "orbicularis", "temporalis", "levator", "oris", "jaw",
                                                "tongue", "special", "risorius", "eye")) or bone_of[i] == "")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not (v.co.z > head_top - 0.075 or (v.co.z > head_top - 0.17 and v.co.y > neck.y - 0.02))], context="VERTS")
bm.normal_update()
for v in bm.verts:
    v.co += v.normal * 0.009
hair_mesh = bpy.data.meshes.new("hair")
bm.to_mesh(hair_mesh)
bm.free()
hair_mesh.materials.append(material("hair", (32, 23, 18), rough=0.85, weave=1.0))
attach(bpy.data.objects.new("hair", hair_mesh))
white = material("eye", (200, 196, 190), rough=0.4)
iris = material("iris", (45, 30, 20), rough=0.3)
for s in "LR":
    at = joint(f"eye.{s}")
    for radius, shift, mat in ((0.0115, 0.0, white), (0.0052, -0.0085, iris)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=radius, location=at + Vector((0, shift, 0)))
        ball = bpy.context.object
        ball.data.materials.append(mat)
        ball.parent = root
bpy.data.objects.remove(body, do_unlink=True)
bpy.data.objects.remove(rig, do_unlink=True)

# ---------- scene ----------
bpy.ops.mesh.primitive_plane_add(size=300)
bpy.context.object.data.materials.append(material("ground", (96, 112, 62)))
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy, sun.data.color = 3.4, (1.0, 0.96, 0.9)
sun.rotation_euler = Euler((math.radians(48), 0, math.radians(-30)))
scene.collection.objects.link(sun)
scene.world = bpy.data.worlds.new("sky")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes["Background"]
sky.inputs["Color"].default_value = (0.45, 0.65, 1.0, 1)
sky.inputs["Strength"].default_value = 0.65
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
scene.cycles.device = "GPU"
scene.cycles.samples = 64
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x, scene.render.resolution_y = 900, 1100

# name, person yaw, horizontal distance, camera height, aim height, field of view
SHOTS = (("mpfb_front", 0, 2.1, 1.7, 1.02, 66), ("mpfb_back", 180, 2.1, 1.7, 1.02, 66),
         ("mpfb_side", 125, 2.1, 1.7, 1.02, 66), ("mpfb_close", -20, 1.6, 1.65, 1.28, 46),
         ("mpfb_drone_6m", 160, 6.0, 4.0, 1.0, 66))
for name, yaw, dist, height, aim, fov in SHOTS:
    root.rotation_euler = Euler((0, 0, math.radians(yaw)))
    cam.data.angle = math.radians(fov)
    cam.location = Vector((0, -dist, height))
    cam.rotation_euler = (Vector((0, 0, aim)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    scene.render.filepath = str(OUT / f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print("SHOT", name)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "mpfb_shirt.blend"))
