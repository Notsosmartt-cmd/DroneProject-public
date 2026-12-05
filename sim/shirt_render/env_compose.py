"""Build a place out of a download that only holds parts. Changes memory only, never the file."""
import math
import random

import bpy
import numpy as np
from mathutils import Matrix, Vector

TILE = 8.0
GRID = 7        # tiles each way: a 56 m square lawn


def ground_material():
    """Mottled green for the land beyond the grass tiles."""
    mat = bpy.data.materials.new("far_ground")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    where, noise = nodes.new("ShaderNodeNewGeometry"), nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value, noise.inputs["Detail"].default_value = 0.6, 8.0
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.68
    ramp.color_ramp.elements[0].color = (0.035, 0.085, 0.008, 1)
    ramp.color_ramp.elements[1].color = (0.17, 0.30, 0.03, 1)
    links.new(where.outputs["Position"], noise.inputs["Vector"])
    links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
    nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.95
    return mat


def trunk_xy(obj):
    co = np.empty(len(obj.data.vertices) * 3)
    obj.data.vertices.foreach_get("co", co)
    m = np.array(obj.matrix_world)
    world = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    low = world[(world[:, 2] > 0.2) & (world[:, 2] < 1.2)]
    return Vector((*np.median(low[:, :2], axis=0), 0.0))


def grass_trees(seed=3):
    """BlendSwap 16674: two 8 m grass patches and four tree objects in a row, with no ground around or sky."""
    scene, rng = bpy.context.scene, random.Random(seed)
    originals = list(bpy.data.objects)
    patch = bpy.data.objects["grass_system_lowpoly"]            # the flat one, so tiles meet without steps
    trees = [bpy.data.objects[n] for n in ("oaktree1", "oaktree2", "oaktree3", "birchtree1")]
    bpy.context.view_layer.update()
    trunks = {t.name: trunk_xy(t) for t in trees}
    corners = [patch.matrix_world @ Vector(c) for c in patch.bound_box]
    centre = sum(corners, Vector()) / 8

    # the grass was saved switched off for rendering; ray casts do without it (tens of thousands of tufts a tile)
    # the render-only displacement goes too: it opened gaps between tiles and moved the ground away from the ray casts
    for mod in patch.modifiers:
        if mod.type == "PARTICLE_SYSTEM":
            mod.show_render, mod.show_viewport = True, False
        elif mod.type == "DISPLACE":
            mod.show_render = mod.show_viewport = False

    tile = bpy.data.collections.new("lawn_tile")                # not linked to the scene: only its instances show
    for collection in list(patch.users_collection):
        collection.objects.unlink(patch)
    tile.objects.link(patch)
    tile.instance_offset = (centre.x, centre.y, 0.0)
    for i in range(GRID):
        for j in range(GRID):
            empty = bpy.data.objects.new(f"lawn_{i}_{j}", None)
            empty.instance_type, empty.instance_collection = "COLLECTION", tile
            empty.location = ((i - GRID // 2) * TILE, (j - GRID // 2) * TILE, 0.0)
            empty.rotation_euler.z = rng.randrange(4) * math.pi / 2
            scene.collection.objects.link(empty)

    def plant(source, x, y, turn):
        pivot = trunks[source.name]
        if any(math.isnan(c) for c in pivot):
            # oaktree3 has no trunk vertices between 0.2 and 1.2 m, so its pivot is NaN: its copies used to be linked at
            # NaN positions (not drawn, but invalid bounds in the renderer; found 2026-12-04 while tracing Cycles
            # crashes). Skipped; the random numbers were drawn by the caller, so every other tree keeps its place.
            return
        copy = source.copy()
        copy.hide_render = copy.hide_viewport = False
        scene.collection.objects.link(copy)
        copy.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Translation(-pivot) @ source.matrix_world

    for k in range(22):                                          # a ring of trees hides the edge of the lawn
        a, r = (k + rng.uniform(-0.3, 0.3)) * math.tau / 22, rng.uniform(23, 42)
        plant(rng.choice(trees), r * math.cos(a), r * math.sin(a), rng.uniform(0, math.tau))
    for k in range(3):                                           # a few inside it to walk behind
        a, r = (k + rng.uniform(-0.3, 0.3)) * math.tau / 3, rng.uniform(9, 15)
        plant(rng.choice(trees[:3]), r * math.cos(a), r * math.sin(a), rng.uniform(0, math.tau))

    # hide the author's row of parts and their lamp; move the tuft models out of sight (instances ignore where they sit)
    for obj in originals:
        if obj is patch or obj.type == "CAMERA":
            continue
        if obj.type == "LIGHT" or obj in trees or obj.name.startswith("grass_system") or obj.name == "grass_mesh.001":
            obj.hide_render = obj.hide_viewport = True
        else:
            obj.location.z -= 300

    bpy.ops.mesh.primitive_plane_add(size=800, location=(0, 0, -0.03))
    far = bpy.context.object
    far.name = "far_ground"
    far.data.materials.append(ground_material())
    scene.view_settings.view_transform = "AgX"                   # the file's "Standard" clips under a bright sun
    bpy.context.view_layer.update()


COMPOSE = {"grass_trees": grass_trees}
