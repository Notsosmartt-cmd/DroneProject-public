"""Rough test render of the shirt on a stand-in figure, seen from drone viewpoints.

Run after prep_shirt.py:
    blender --background --factory-startup --python render_shirt.py

The "model" is each flat-lay cutout puffed into two shells. It shows one side at a
time and is not a wearable 3D garment. Camera: 66 degree horizontal field of view
(assumed). Writes images and box labels to out/.
"""
import json
import math
import time
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Vector

OUT = Path(__file__).resolve().parent / "out"
SPAN_M = 1.55      # cuff to cuff in the cutout (estimate)
COLLAR_Z = 1.52    # height of the collar on the figure (estimate)
STEP = 3           # grid spacing in cutout pixels

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def material(name, color=None, image=None, rough=0.9):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Specular IOR Level"].default_value = 0.1
    if image:
        tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(str(image))
        tex.extension = "EXTEND"
        mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (*color, 1)
    return mat


def linear(rgb):
    return tuple((c / 255 / 12.92) if c / 255 <= 0.04045 else (((c / 255) + 0.055) / 1.055) ** 2.4 for c in rgb)


def shirt(side, parent):
    data = np.load(OUT / f"{side}.npz")
    mask, dist = data["mask"], data["dist"]
    h, w = mask.shape
    mpp = SPAN_M / w
    mid = float(data["hem_mid"])
    ys, xs = list(range(0, h, STEP)), list(range(0, w, STEP))
    inside = np.array([[mask[y, x] for x in xs] for y in ys])
    textured = material(f"{side}_print", image=OUT / f"{side}_texture.png")
    plain = material(f"{side}_plain", color=linear((12, 39, 103)))
    made = []
    for sign, mat in ((-1, textured), (1, plain)):   # -Y faces the camera
        index, verts, uvs, faces = {}, [], [], []

        def vert(j, i):
            if (j, i) not in index:
                y, x = ys[j], xs[i]
                # zero at the outline so the two shells meet there
                depth = 0.11 * math.sqrt(min(max(dist[y, x] - 1.6 * STEP, 0) * mpp / 0.14, 1.0))
                index[(j, i)] = len(verts)
                verts.append(((x - mid) * mpp, sign * depth, COLLAR_Z - y * mpp))
                uvs.append((x / (w - 1), 1 - y / (h - 1)))
            return index[(j, i)]

        for j in range(len(ys) - 1):
            for i in range(len(xs) - 1):
                if inside[j:j + 2, i:i + 2].all():
                    face = [vert(j, i), vert(j + 1, i), vert(j + 1, i + 1), vert(j, i + 1)]
                    faces.append(face if sign < 0 else face[::-1])
        mesh = bpy.data.meshes.new(f"{side}{sign}")
        mesh.from_pydata(verts, [], faces)
        layer = mesh.uv_layers.new()
        for poly in mesh.polygons:
            poly.use_smooth = True
            for li in poly.loop_indices:
                layer.data[li].uv = uvs[mesh.loops[li].vertex_index]
        mesh.materials.append(mat)
        obj = bpy.data.objects.new(mesh.name, mesh)
        scene.collection.objects.link(obj)
        obj.parent = parent
        made.append(obj)
    # cuff positions, for stand-in hands
    cuffs = []
    for cols in (slice(0, int(w * 0.025)), slice(int(w * 0.975), w)):
        py, px = np.nonzero(mask[:, cols])
        x = px.mean() + (cols.start or 0)
        cuffs.append(((x - mid) * mpp, COLLAR_Z - py.mean() * mpp))
    bottom = COLLAR_Z - h * mpp
    return made, cuffs, bottom


def add(obj, mat, parent):
    obj.data.materials.append(mat)
    obj.parent = parent
    bpy.ops.object.shade_smooth()
    return obj


def figure(side):
    root = bpy.data.objects.new(f"person_{side}", None)
    scene.collection.objects.link(root)
    parts, cuffs, bottom = shirt(side, root)
    skin = material("skin", color=linear((176, 128, 102)), rough=0.6)
    hair = material("hair", color=linear((38, 26, 20)))
    jeans = material("jeans", color=linear((52, 55, 62)))
    shoes = material("shoes", color=linear((225, 225, 222)))

    def sphere(loc, scale, mat):
        bpy.ops.mesh.primitive_uv_sphere_add(location=loc, segments=32, ring_count=16)
        o = bpy.context.object
        o.scale = scale
        parts.append(add(o, mat, root))

    def tube(loc, radius, length, mat):
        bpy.ops.mesh.primitive_cylinder_add(location=loc, radius=radius, depth=length, vertices=32)
        parts.append(add(bpy.context.object, mat, root))

    tube((0, 0, COLLAR_Z + 0.02), 0.055, 0.14, skin)
    sphere((0, 0, COLLAR_Z + 0.17), (0.095, 0.105, 0.125), hair if side == "back" else skin)
    if side == "front":
        sphere((0, 0.015, COLLAR_Z + 0.21), (0.102, 0.108, 0.105), hair)
    tube((0, 0, 0.86), 0.15, 0.18, jeans)
    parts[-1].scale = (1, 0.5, 1)      # flat enough to stay inside the shirt
    for x in (-0.095, 0.095):
        tube((x, 0, 0.45), 0.082, 0.86, jeans)
        sphere((x, -0.03, 0.045), (0.065, 0.14, 0.048), shoes)
    for x, z in cuffs:
        sphere((x * 1.02, 0, z - 0.03), (0.04, 0.028, 0.065), skin)
    return root, parts


def ground():
    bpy.ops.mesh.primitive_plane_add(size=300)
    mat = material("grass", color=(0.1, 0.2, 0.04))
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    coord = nodes.new("ShaderNodeNewGeometry")
    noise = nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 7.0
    noise.inputs["Detail"].default_value = 12.0
    noise.inputs["Roughness"].default_value = 0.75
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[0].color = (0.025, 0.055, 0.008, 1)
    ramp.color_ramp.elements[1].position = 0.72
    ramp.color_ramp.elements[1].color = (0.22, 0.27, 0.07, 1)
    links.new(coord.outputs["Position"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
    bpy.context.object.data.materials.append(mat)


# name: sun strength, sun colour, sun rotation (degrees), sky colour, sky strength
LIGHT = {
    "sun": (3.6, (1.0, 0.96, 0.9), (45, 0, -35), (0.45, 0.65, 1.0), 0.65),
    "backlit": (4.0, (1.0, 0.9, 0.75), (-68, 0, 25), (0.45, 0.6, 0.95), 0.35),
    "overcast": (0.3, (1.0, 1.0, 1.0), (20, 0, 0), (0.75, 0.78, 0.82), 1.25),
}

sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.angle = math.radians(0.6)
scene.collection.objects.link(sun)
scene.world = bpy.data.worlds.new("sky")
scene.world.use_nodes = True
sky = scene.world.node_tree.nodes["Background"]
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
cam.data.sensor_width = 36
cam.data.angle = math.radians(66)
scene.collection.objects.link(cam)
scene.camera = cam

ground()
figures = {side: figure(side) for side in ("front", "back")}

scene.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "OPTIX"
prefs.get_devices()
for d in prefs.devices:
    d.use = d.type == "OPTIX"
scene.cycles.device = "GPU"
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.view_settings.view_transform = "Standard"   # keeps the shirt's blue from being re-graded
scene.render.resolution_x, scene.render.resolution_y = 1920, 1080

# name, side, light, horizontal distance m, camera height m, figure yaw degrees
SHOTS = [
    ("close_back", "back", "sun", 2.7, 1.9, 0),
    ("close_front", "front", "sun", 2.7, 1.9, 0),
    ("back_6m_sun", "back", "sun", 6.0, 4.0, 20),
    ("back_6m_backlit", "back", "backlit", 6.0, 4.0, 20),
    ("front_6m_overcast", "front", "overcast", 6.0, 4.0, -20),
    ("back_10m_sun", "back", "sun", 10.0, 5.0, -15),
]

labels = {}
for name, side, light, dist_m, height, yaw in SHOTS:
    for key, (root, parts) in figures.items():
        root.rotation_euler = Euler((0, 0, math.radians(yaw)))
        for p in parts:
            p.hide_render = key != side
    strength, color, rot, sky_color, sky_strength = LIGHT[light]
    sun.data.energy, sun.data.color = strength, color
    sun.rotation_euler = Euler(tuple(math.radians(a) for a in rot))
    sky.inputs["Color"].default_value = (*sky_color, 1)
    sky.inputs["Strength"].default_value = sky_strength
    target = Vector((0, 0, 1.1 if dist_m > 3 else 1.15))
    cam.location = Vector((0, -dist_m, height))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()

    # automatic label: the box around the shirt in this frame
    pts = []
    for p in figures[side][1][:2]:
        for v in p.data.vertices:
            c = world_to_camera_view(scene, cam, p.matrix_world @ v.co)
            pts.append((c.x * 1920, (1 - c.y) * 1080))
    pts = np.array(pts)
    box = [int(pts[:, 0].min()), int(pts[:, 1].min()), int(pts[:, 0].max()), int(pts[:, 1].max())]

    scene.render.filepath = str(OUT / f"{name}.png")
    start = time.time()
    bpy.ops.render.render(write_still=True)
    labels[name] = {"shirt_box_xyxy": box, "light": light, "distance_m": dist_m, "seconds": round(time.time() - start, 2)}
    print("SHOT", name, labels[name])

(OUT / "labels.json").write_text(json.dumps(labels, indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT / "shirt_test.blend"))
