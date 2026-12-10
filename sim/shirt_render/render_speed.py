"""Render speed options for the data generator (docs/RENDER_SPEED_PLAN.md, steps 5 and 6; first used for version 3.2).

Each option changes the images a little, so a batch rendered with any of them belongs to a version of its own
(docs/DATA_POOLS.md rule 1). Changes memory only, never the scene file.

- thin_grass(name, fraction): fewer grass blades and tufts. Where most of a still's time goes in the grass scenes is
  Cycles handing millions of instances to the renderer on one core (Grassland 6.1 million, Grass and trees 3.4 million),
  once for every render. Grassland's grass is scattered by geometry nodes: its render-time density input is multiplied
  by `fraction` (a Math node after the group input), so the viewport density that the ray casts see is unchanged. Grass and trees' tufts are child particles: Blender's
  Simplify setting renders `fraction` of them. Trees, bushes, rocks and the ground are not touched.
- cull(name, margin, keep_m): Cycles camera culling for the scattered grass only: instances outside the camera's view
  (plus `margin` of its width) are not handed over, except those within `keep_m` metres of the camera, which still cast
  shadows into the view. Trees are never culled, so their shadows from outside the frame stay.
- expose_and_save(path, target): one render per still for the image. The old way metered two quarter-size previews,
  each a full hand-over; here the image is rendered once at exposure 0, and the exposure is found by saving the same
  render result with other view exposures (no new render) and metering it the same way, centre-weighted.
"""
import math

import bpy
import numpy as np

# grass and other low scatter by scene: (kind, object, node group); trees and bushes are left alone
GRASS = {
    "grassland": [("geonodes_input", "Geometry Nodes.002", "Grass dencity Render")],   # instances collection "grasss"
    "grass_trees": [("children", None, None)],                       # tufts on the lawn tiles (env_compose.grass_trees)
    "yard": [("children", None, None)],                              # composed on the same lawn (env_compose_v32)
    "yard_test": [("children", None, None)],
    "pine_ridge": [],                                                 # grass is already light (7,300 objects in all)
}
CULLABLE = {
    "grassland": ["Plane"],
    "grass_trees": ["grass_system_lowpoly"],
    "yard": ["grass_system_lowpoly"],
    "yard_test": ["grass_system_lowpoly"],
    "pine_ridge": ["grass scatter", "grass scatter.001"],
    "summer_garden": ["Plane.023"],
    "winter_forest": ["Plane.008"],                                  # falling-snow particles
}


def thin_grass(name, fraction):
    """Returns a record of what was changed, for the batch record."""
    done = []
    if fraction >= 0.999:
        return done
    for kind, a, b in GRASS.get(name, []):
        if kind == "geonodes_input":
            # the render-time density input only (the viewport density, which the ray casts see, is left alone)
            group = bpy.data.node_groups[a]
            for node in [n for n in group.nodes if n.bl_idname == "NodeGroupInput"]:
                out = node.outputs.get(b)
                if out is None or not out.links:
                    continue
                mul = group.nodes.new("ShaderNodeMath")
                mul.operation = "MULTIPLY"
                mul.inputs[1].default_value = fraction
                targets = [l.to_socket for l in out.links]
                for l in list(out.links):
                    group.links.remove(l)
                group.links.new(out, mul.inputs[0])
                for sock in targets:
                    group.links.new(mul.outputs[0], sock)
                done.append(f"{a}: input '{b}' x {fraction}")
        elif kind == "children":
            scene = bpy.context.scene
            scene.render.use_simplify = True
            scene.render.simplify_child_particles_render = fraction
            done.append(f"child particles rendered x {fraction} (Simplify)")
    bpy.context.view_layer.update()
    return done


def cull(name, margin=0.1, keep_m=4.0):
    names = [n for n in CULLABLE.get(name, []) if n in bpy.data.objects]
    if margin <= 0 or not names:
        return []
    cy = bpy.context.scene.cycles
    cy.use_camera_cull, cy.camera_cull_margin = True, margin
    cy.use_distance_cull, cy.distance_cull_margin = True, keep_m
    for n in names:
        ob = bpy.data.objects[n]
        ob.cycles.use_camera_cull = True
        ob.cycles.use_distance_cull = True
    # objects that instance a culled object through a collection (Grass and trees' lawn tiles) carry the flag too
    for ob in bpy.data.objects:
        if ob.instance_type == "COLLECTION" and ob.instance_collection and any(n in ob.instance_collection.objects for n in names):
            ob.cycles.use_camera_cull = True
            ob.cycles.use_distance_cull = True
    return [f"camera culling margin {margin}, kept within {keep_m} m: {', '.join(names)}"]


def _meter(path, w_keep=None):
    image = bpy.data.images.load(str(path))
    w, h = image.size
    px = np.empty(w * h * 4, dtype=np.float32)
    image.pixels.foreach_get(px)
    bpy.data.images.remove(image)
    rgb = px.reshape(h, w, 4)[..., :3]
    luma = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    weight = np.ones_like(luma)
    weight[h // 4:3 * h // 4, w // 4:3 * w // 4] = 3.0
    return float((luma * weight).sum() / weight.sum())


def expose_and_save(path, meter_path, target=0.40, rounds=4):
    """Render once (exposure 0) and save with the exposure that brings the centre-weighted mean display brightness
    near `target`. Returns the exposure in stops, clamped to -3..+5 as before."""
    scene = bpy.context.scene
    scene.view_settings.exposure = 0.0
    bpy.ops.render.render(write_still=False)
    result = bpy.data.images["Render Result"]
    for _ in range(rounds):
        result.save_render(str(meter_path))
        mean = _meter(meter_path)
        step = math.log2(target / max(mean, 1e-3)) * 2.2
        scene.view_settings.exposure = float(np.clip(scene.view_settings.exposure + step, -3.0, 5.0))
        if abs(step) < 0.05:
            break
    result.save_render(str(path))
    return round(scene.view_settings.exposure, 2)
