"""Composed places for the version 3.2 generator (vision track step 8). Changes memory only, never a file.

The seven downloaded scenes hold four landscapes and no house or yard, and the test split had three places. These
composers lay out a new place for each run from parts already on this PC:
- yard: the Grass and trees lawn and trees (env_compose.grass_trees), a house, a shed, fence runs, a driveway and
  garden things from the City scene, placed around the lawn at random distances and turns for each run.
  Training yards and test yards use different City buildings (YARD_PARTS), so a test yard's buildings were never in a
  training image (the lawn and trees are those of a training scene: say so when reporting test-yard results).
- woodland: the Grass and trees tree models planted on a jittered grid at a trunk spacing drawn per run (3, 5 or 8 m)
  on a leaf-litter floor (Poly Haven brown_mud_leaves_01 or forrest_ground_01), for views 2-3.5 m up among trunks.
Each takes the run's seed, so a run rebuilds the same place.
"""
import math
import random
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

from env_compose import grass_trees, trunk_xy

HERE = Path(__file__).resolve().parent
ENVS = HERE.parent / "environments"
POLYHAVEN = ENVS / "polyhaven"
WOODLAND_FIT = False   # version 3.3 (env_render.py --v33) sets True: trees scaled to the spacing; False keeps version 3.2's woodland
YARD_PARTS = {
    "train": {"house": ["OLD BRICK HOUSE"], "shed": ["Barn", "Warehouse"], "fence": ["Fence wood", "Fanche"],
              "extra": ["bushes.001", "Summer cafe", "Wood"]},
    "test": {"house": ["STAR BAR", "LIVE MUSIC BAR"], "shed": ["Tank", "Barrier old"], "fence": ["Fence metal"],
             "extra": ["filling station", "Bus stop"]},
}


def _append(names):
    """Append objects from the City scene by name (with their meshes, materials and images)."""
    path = ENVS / "city_day" / "scene.blend"
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in names]
    got = {}
    for ob in dst.objects:
        if ob is None:
            continue
        ob.parent = None
        bpy.context.scene.collection.objects.link(ob)
        got[ob.name.split(".0")[0] if ob.name not in names else ob.name] = ob
    return got


def _place(ob, x, y, turn):
    """Stand an object's bounding box bottom centre at (x, y, 0), turned about z."""
    bpy.context.view_layer.update()
    corners = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    cx = sum(c.x for c in corners) / 8
    cy = sum(c.y for c in corners) / 8
    bottom = min(c.z for c in corners)
    ob.matrix_world = Matrix.Translation((x, y, 0.0)) @ Matrix.Rotation(turn, 4, "Z") @ Matrix.Translation((-cx, -cy, -bottom)) @ ob.matrix_world
    corners = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    return max(max(abs(c.x - x), abs(c.y - y)) for c in corners)


def pbr_ground(tex, scale_m=2.0, name="floor"):
    folder = POLYHAVEN / "textures" / tex
    mat = bpy.data.materials.new(f"{name}_{tex}")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    bsdf = nodes["Principled BSDF"]
    coord, mapping = nodes.new("ShaderNodeTexCoord"), nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1 / scale_m,) * 3
    links.new(coord.outputs["Object"], mapping.inputs["Vector"])

    def image(kind, colour):
        node = nodes.new("ShaderNodeTexImage")
        node.image = bpy.data.images.load(str(folder / f"{tex}_{kind}_2k.jpg"), check_existing=True)
        if not colour:
            node.image.colorspace_settings.name = "Non-Color"
        links.new(mapping.outputs["Vector"], node.inputs["Vector"])
        return node

    diff, rough, nor = image("diff", True), image("rough", False), image("nor_gl", False)
    links.new(diff.outputs["Color"], bsdf.inputs["Base Color"])
    links.new(rough.outputs["Color"], bsdf.inputs["Roughness"])
    nmap = nodes.new("ShaderNodeNormalMap")
    links.new(nor.outputs["Color"], nmap.inputs["Color"])
    links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def _slab(name, size_x, size_y, x, y, turn, rgb, rough=0.7):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, 0.01))
    ob = bpy.context.object
    ob.name = name
    ob.scale = (size_x, size_y, 1)
    ob.rotation_euler.z = turn
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    ob.data.materials.append(mat)
    return ob


def yard(seed=3, test=False):
    """A lawn yard: grass_trees' lawn and trees, then a house, a shed, fence runs, a driveway and garden things."""
    grass_trees(seed)
    rng = random.Random(seed * 7 + (1 if test else 0))
    parts = YARD_PARTS["test" if test else "train"]
    wanted = [n for group in parts.values() for n in group]
    got = _append(wanted)
    placed = []
    a0 = rng.uniform(0, math.tau)
    house = got.get(rng.choice(parts["house"]))
    if house:
        r = rng.uniform(17, 22)
        _place(house, r * math.cos(a0), r * math.sin(a0), a0 + math.pi / 2 + rng.uniform(-0.3, 0.3))
        placed.append(house.name)
        _slab("driveway", 4.0, 14.0, (r - 9) * math.cos(a0 + 0.35), (r - 9) * math.sin(a0 + 0.35), a0 + math.pi / 2, (0.08, 0.08, 0.085), 0.55)
    shed = got.get(rng.choice(parts["shed"]))
    if shed:
        a = a0 + rng.uniform(1.6, 2.6) * rng.choice((-1, 1))
        r = rng.uniform(12, 17)
        _place(shed, r * math.cos(a), r * math.sin(a), a + math.pi / 2 + rng.uniform(-0.4, 0.4))
        placed.append(shed.name)
    for name in parts["fence"]:
        ob = got.get(name)
        if ob is None:
            continue
        a = a0 + math.pi + rng.uniform(-0.8, 0.8)
        r = rng.uniform(16, 21)
        _place(ob, r * math.cos(a), r * math.sin(a), a + math.pi / 2)
        placed.append(ob.name)
    for name in parts["extra"]:
        ob = got.get(name)
        if ob is None or rng.random() < 0.3:
            if ob is not None:
                ob.hide_render = ob.hide_viewport = True
            continue
        a, r = rng.uniform(0, math.tau), rng.uniform(9, 16)
        _place(ob, r * math.cos(a), r * math.sin(a), rng.uniform(0, math.tau))
        placed.append(ob.name)
    for name, ob in got.items():
        if ob.name not in placed and not ob.hide_render:
            ob.hide_render = ob.hide_viewport = True
    bpy.context.view_layer.update()
    return {"yard": "test" if test else "train", "parts": placed}


def yard_test(seed=3):
    return yard(seed, test=True)


def woodland(seed=3):
    """Trees on a jittered grid at a spacing drawn per run, on a leaf-litter floor, with a few small clearings."""
    scene, rng = bpy.context.scene, random.Random(seed * 13 + 5)
    trees = [bpy.data.objects[n] for n in ("oaktree1", "oaktree2", "birchtree1")]
    bpy.context.view_layer.update()
    pivots = {t.name: trunk_xy(t) for t in trees}
    spacing = rng.choice((3.0, 5.0, 8.0))
    floor_tex = rng.choice(("brown_mud_leaves_01", "forrest_ground_01"))
    # hide the downloaded file's parts and lamp; the floor replaces the lawn
    for obj in list(bpy.data.objects):
        if obj.type == "CAMERA":
            continue
        obj.hide_render = obj.hide_viewport = True
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0))
    floor = bpy.context.object
    floor.name = "woodland_floor"
    floor.data.materials.append(pbr_ground(floor_tex, 2.0, "woodland"))
    clearings = [(rng.uniform(-12, 12), rng.uniform(-12, 12), rng.uniform(2.5, 4.5)) for _ in range(rng.randint(1, 3))]
    n = 0
    half = 40.0
    steps = int(2 * half / spacing)
    for i in range(steps + 1):
        for j in range(steps + 1):
            x = -half + i * spacing + rng.uniform(-0.35, 0.35) * spacing
            y = -half + j * spacing + rng.uniform(-0.35, 0.35) * spacing
            if any(math.hypot(x - cx, y - cy) < cr for cx, cy, cr in clearings):
                continue
            src = rng.choice(trees)
            copy = src.copy()
            copy.hide_render = copy.hide_viewport = False
            scene.collection.objects.link(copy)
            scale = rng.uniform(0.75, 1.15)
            if WOODLAND_FIT:                         # version 3.3: canopy about 1.3 x the spacing (3 m of full oaks is a thicket)
                width = max(src.dimensions.x, src.dimensions.y) or 1.0
                scale *= min(1.0, 1.3 * spacing / width)
            copy.matrix_world = (Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rng.uniform(0, math.tau), 4, "Z") @ Matrix.Scale(scale, 4)
                                 @ Matrix.Translation(-pivots[src.name]) @ src.matrix_world)
            n += 1
    scene.view_settings.view_transform = "AgX"
    bpy.context.view_layer.update()
    return {"woodland": True, "spacing_m": spacing, "floor": floor_tex, "trees": n, "clearings": len(clearings)}


COMPOSE_V32 = {"yard": yard, "yard_test": yard_test, "woodland": woodland}
