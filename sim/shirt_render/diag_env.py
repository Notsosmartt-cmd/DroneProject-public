"""Find where a scene's viewport (what ray casts see) differs from its render, and list render settings."""
import json

import bpy

scene = bpy.context.scene
report = {"particles": [], "modifiers": [], "hidden_differs": [], "is_viewport_nodes": [], "curves": []}
for o in bpy.data.objects:
    for ps in getattr(o, "particle_systems", []):
        s = ps.settings
        report["particles"].append({"object": o.name, "type": s.type, "render_as": s.render_type, "count": s.count,
                                    "display_percent": s.display_percentage, "children": s.child_type,
                                    "children_view": getattr(s, "child_percent", None), "children_render": getattr(s, "rendered_child_count", None),
                                    "instance": getattr(s.instance_collection, "name", None) or getattr(s.instance_object, "name", None)})
    for m in o.modifiers:
        if m.show_viewport != m.show_render or (m.type == "SUBSURF" and m.levels != m.render_levels):
            report["modifiers"].append([o.name, m.type, m.show_viewport, m.show_render])
    if o.hide_viewport != o.hide_render:
        report["hidden_differs"].append([o.name, o.hide_viewport, o.hide_render])
    if o.type in ("CURVE", "CURVES"):
        report["curves"].append(o.name)
for g in bpy.data.node_groups:
    if any(n.bl_idname == "GeometryNodeIsViewport" for n in g.nodes):
        report["is_viewport_nodes"].append(g.name)
c = scene.cycles
report["cycles"] = {k: getattr(c, k) for k in ("max_bounces", "transparent_max_bounces", "diffuse_bounces", "glossy_bounces",
                                                "volume_bounces", "use_adaptive_sampling", "adaptive_threshold", "use_light_tree")}
report["simplify"] = [scene.render.use_simplify, scene.render.simplify_subdivision, scene.render.simplify_child_particles]
report["hair_shape"] = getattr(scene.cycles_curves, "shape", None)
for key in ("particles", "modifiers", "hidden_differs", "curves"):
    report[key] = [len(report[key]), report[key][:8]]
print("DIAG " + json.dumps(report))
