"""Read-only count of what a Blender scene holds, as a first look before copying its layout into Gazebo
(docs/SIM_PLAN.md, phase 10A). Nothing is saved to the scene.

    blender -b --disable-autoexec sim/environments/<scene>/scene.blend --python sim/gazebo/scene_inventory.py -- out.json

Counts every evaluated instance, so objects scattered by geometry nodes or particle systems are included, at the
density the file opens with (render-time density is higher for grass). Lists the large ones (taller than 1.5 m or
wider than 3 m) by source object with their count, size and face count, the extent they cover, and the widest objects
(the ground candidates) with their height range. Grass and trees is built in memory by sim/shirt_render/env_compose.py,
so its file shows the parts only.
"""
import json
import sys
import time
from collections import Counter, defaultdict

import bpy
from mathutils import Vector

out_path = sys.argv[sys.argv.index("--") + 1]
t0 = time.time()
sc = bpy.context.scene
res = {"file": bpy.data.filepath, "blender": bpy.app.version_string, "unit_scale": sc.unit_settings.scale_length,
       "scene_objects": len(sc.objects), "by_type": dict(Counter(o.type for o in sc.objects)),
       "with_geometry_nodes": sum(any(m.type == "NODES" for m in o.modifiers) for o in sc.objects),
       "with_particles": sum(bool(o.particle_systems) for o in sc.objects),
       "collection_instances": sum(o.instance_type == "COLLECTION" for o in sc.objects),
       "volumes": [o.name for o in sc.objects if o.type == "VOLUME"][:10]}

dg = bpy.context.evaluated_depsgraph_get()
solid = ("MESH", "CURVE", "SURFACE", "META", "FONT")
n_all = 0
count = Counter()            # instances per source object
n_scattered = Counter()      # of those, instances made by an instancer
local = {}                   # source object -> (corners, polygons)
large = defaultdict(list)    # source object -> [(x, y, zmin, zmax, width, depth, scattered)]
lo, hi = [1e18] * 3, [-1e18] * 3
for inst in dg.object_instances:
    n_all += 1
    ob = inst.object
    if ob.type not in solid:
        continue
    name = ob.original.name if ob.original else ob.name
    count[name] += 1
    if inst.is_instance:
        n_scattered[name] += 1
    if name not in local:
        polys = len(ob.data.polygons) if ob.type == "MESH" else 0
        local[name] = ([Vector(c) for c in ob.bound_box], polys, max(ob.dimensions) if ob.dimensions else 0.0)
    corners, polys, _ = local[name]
    m = inst.matrix_world
    scale = max(m.to_scale())
    span = max((corners[6] - corners[0]).length, 1e-9) * scale
    if span < 1.0:           # cheap skip for grass blades, leaves, stones
        continue
    pts = [m @ c for c in corners]
    xs, ys, zs = [p.x for p in pts], [p.y for p in pts], [p.z for p in pts]
    w, d, h = max(xs) - min(xs), max(ys) - min(ys), max(zs) - min(zs)
    if h > 1.5 or max(w, d) > 3.0:
        if len(large[name]) < 20000:
            large[name].append((round((min(xs) + max(xs)) / 2, 2), round((min(ys) + max(ys)) / 2, 2), round(min(zs), 2),
                                round(max(zs), 2), round(w, 2), round(d, 2), bool(inst.is_instance)))
        for k, (a, b) in enumerate(((min(xs), max(xs)), (min(ys), max(ys)), (min(zs), max(zs)))):
            lo[k], hi[k] = min(lo[k], a), max(hi[k], b)

res["instances_all"] = n_all
res["solid_instances"] = sum(count.values())
res["distinct_solid_sources"] = len(count)
res["most_repeated"] = [(n, c, n_scattered[n], local[n][1]) for n, c in count.most_common(12)]
res["large_instances"] = sum(len(v) for v in large.values())
res["large_sources"] = len(large)
res["extent_of_large"] = {"x": [round(lo[0], 1), round(hi[0], 1)], "y": [round(lo[1], 1), round(hi[1], 1)],
                          "z": [round(lo[2], 1), round(hi[2], 1)]}
rows = []
for n, v in large.items():
    hs = sorted(r[3] - r[2] for r in v)
    ws = sorted(max(r[4], r[5]) for r in v)
    rows.append({"source": n, "count": len(v), "scattered": sum(r[6] for r in v), "polygons": local[n][1],
                 "height_median": round(hs[len(hs) // 2], 2), "height_max": round(hs[-1], 2),
                 "width_median": round(ws[len(ws) // 2], 2), "width_max": round(ws[-1], 2)})
rows.sort(key=lambda r: -r["count"])
res["large_by_source"] = rows[:60]
# the widest things are the ground candidates: report their relief
ground = sorted(((max(r[4], r[5]), n, r) for n, v in large.items() for r in v), reverse=True)[:5]
res["widest"] = [{"source": n, "width": w, "z_min": r[2], "z_max": r[3]} for w, n, r in ground]
res["large_polygons_total"] = sum(local[n][1] * len(v) for n, v in large.items())
res["seconds"] = round(time.time() - t0, 1)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1)
print("INVENTORY", json.dumps({k: res[k] for k in ("scene_objects", "instances_all", "solid_instances", "large_instances",
                                                  "large_sources", "extent_of_large", "seconds")}))
