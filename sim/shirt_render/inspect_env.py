"""Report what is inside a downloaded scene: size, ground, cameras, lights, scripts, missing files.

    blender --background -Y ../environments/<name>/scene.blend --python inspect_env.py
"""
import json
import os
import time

import bpy
from mathutils import Vector

start = time.time()
scene = bpy.context.scene
dg = bpy.context.evaluated_depsgraph_get()

low, high = Vector((1e9,) * 3), Vector((-1e9,) * 3)
meshes, instances, faces, seen, large = 0, 0, 0, {}, []
for inst in dg.object_instances:
    o = inst.object
    if o.type != "MESH":
        continue
    if inst.is_instance:
        instances += 1
    else:
        meshes += 1
    if o.data.name not in seen:
        seen[o.data.name] = len(o.data.polygons)
    faces += seen[o.data.name]
    corners = [inst.matrix_world @ Vector(c) for c in o.bound_box]
    for c in corners:
        low = Vector(map(min, low, c))
        high = Vector(map(max, high, c))
    if not inst.is_instance:
        dims = [max(c[k] for c in corners) - min(c[k] for c in corners) for k in range(3)]
        large.append((dims[0] * dims[1], o.name, [round(d, 1) for d in dims], round(min(c.z for c in corners), 2)))

missing = [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file
           and not os.path.exists(bpy.path.abspath(i.filepath, library=i.library))]
cameras = [{"name": o.name, "location": [round(v, 2) for v in o.matrix_world.translation],
            "lens": round(o.data.lens, 1), "active": o == scene.camera} for o in scene.objects if o.type == "CAMERA"]
world = scene.world
report = {
    "open_and_evaluate_s": round(time.time() - start, 1), "engine": scene.render.engine, "unit_scale": scene.unit_settings.scale_length,
    "mesh_objects": meshes, "instances": instances, "faces_drawn": faces, "unique_faces": sum(seen.values()),
    "bounds_low": [round(v, 1) for v in low], "bounds_high": [round(v, 1) for v in high],
    "largest_footprints": [item[1:] for item in sorted(large, reverse=True)[:6]],
    "cameras": cameras,
    "lights": [(o.data.type, round(o.data.energy, 1)) for o in scene.objects if o.type == "LIGHT"][:12],
    "world_nodes": sorted({n.bl_idname for n in world.node_tree.nodes}) if world and world.node_tree else [],
    "view_transform": scene.view_settings.view_transform, "exposure": scene.view_settings.exposure,
    "text_blocks": [t.name for t in bpy.data.texts], "libraries": [lib.filepath for lib in bpy.data.libraries],
    "script_drivers": sum(1 for o in bpy.data.objects if o.animation_data for d in o.animation_data.drivers
                          if d.driver.type == "SCRIPTED" and not d.driver.is_simple_expression),
    "images": len(bpy.data.images), "missing_images": missing[:10], "missing_count": len(missing),
    "volumes": [m.name for m in bpy.data.materials if m.node_tree and any(
        n.type == "OUTPUT_MATERIAL" and n.inputs["Volume"].is_linked for n in m.node_tree.nodes)][:5],
    "compositor": bool(getattr(scene, "compositing_node_group", None)),
}
print("REPORT " + json.dumps(report))
