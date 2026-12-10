"""Composed places added in version 3.3 (vision track step 8). Changes memory only, never a file.

- street: a road edge on a flat grass verge (Poly Haven grass_ground; the Grass and trees lawn's blades would grow
  through a road): asphalt carriageway, kerb, pavement, lamp posts, the lawn file's trees on the verge and City buildings
  across the road, a new layout per run. Training streets use the training yards' City buildings; test streets
  use the test yards' buildings, the test-only Summer Garden trees, a leafy_grass verge, and park the Desert Highway
  car (a test-only scene's part) at the kerb.
- woodland_test: test-only woodland. The trees are the Summer Garden broadleaves (a test-only scene) and the floor a Poly
  Haven ground the training woodland never uses (leafy_grass or sparse_grass), at a trunk spacing drawn per run.
Each takes the run's seed, so a run rebuilds the same place.
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

from env_compose import trunk_xy
from env_compose_v32 import ENVS, YARD_PARTS, _append, _place, _slab, pbr_ground

STREET_LAMPS = ["Lampposts.003"]          # one 3.7 m post; "Lampposts" is the whole City's set in one mesh, "LAMP" are lights


def _append_from(scene, names):
    path = ENVS / scene / "scene.blend"
    with bpy.data.libraries.load(str(path), link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in names or n.split(".")[0] in names]
    got = []
    for ob in dst.objects:
        if ob is None:
            continue
        ob.parent = None
        bpy.context.scene.collection.objects.link(ob)
        got.append(ob)
    return got


def _box(name, size, centre, turn, rgb, rough=0.8):
    bpy.ops.mesh.primitive_cube_add(size=1, location=centre)
    ob = bpy.context.object
    ob.name = name
    ob.scale = size
    ob.rotation_euler.z = turn
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    ob.data.materials.append(mat)
    return ob


def _plant(sources, rng, spots, scale_to=None):
    """Linked copies of tree objects (sharing their meshes) stood at the given (x, y) spots."""
    scene = bpy.context.scene
    pivots = {t.name: trunk_xy(t) for t in sources}
    for x, y in spots:
        src = rng.choice(sources)
        copy = src.copy()
        copy.hide_render = copy.hide_viewport = False
        scene.collection.objects.link(copy)
        width = max(src.dimensions.x, src.dimensions.y) or 1.0
        scale = rng.uniform(0.8, 1.2) * (min(1.0, scale_to / width) if scale_to else 1.0)
        copy.matrix_world = (Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rng.uniform(0, math.tau), 4, "Z") @ Matrix.Scale(scale, 4)
                             @ Matrix.Translation(-pivots[src.name]) @ src.matrix_world)


def street(seed=3, test=False):
    """A road edge: a grass verge (flat Poly Haven ground; the lawn's grass blades would grow through a road), carriageway,
    kerb, pavement, lamp posts, trees on the verge and buildings beyond the road."""
    scene, rng = bpy.context.scene, random.Random(seed * 11 + (1 if test else 0))
    keep_trees = [bpy.data.objects[n] for n in ("oaktree1", "oaktree2", "birchtree1") if n in bpy.data.objects]
    for obj in list(bpy.data.objects):
        if obj.type != "CAMERA":
            obj.hide_render = obj.hide_viewport = True
    floor_tex = "leafy_grass" if test else "grass_ground"
    bpy.ops.mesh.primitive_plane_add(size=140, location=(0, 0, 0))
    floor = bpy.context.object
    floor.name = "street_floor"
    floor.data.materials.append(pbr_ground(floor_tex, 2.0, "street"))
    a = rng.uniform(0, math.tau)                      # the road runs along this direction
    off = rng.uniform(9.0, 14.0)                      # distance from the centre to the near edge of the pavement
    side = Vector((math.cos(a + math.pi / 2), math.sin(a + math.pi / 2), 0))
    along = Vector((math.cos(a), math.sin(a), 0))
    width, walk = rng.uniform(6.0, 8.0), rng.uniform(1.6, 2.6)
    grey = rng.uniform(0.05, 0.09)
    road_c = side * (off + walk + width / 2)
    _slab("street_road", 140.0, width, road_c.x, road_c.y, a, (grey, grey, grey * 1.05), 0.6)
    walk_c = side * (off + walk / 2)
    concrete = rng.uniform(0.32, 0.45)
    _slab("street_pavement", 140.0, walk, walk_c.x, walk_c.y, a, (concrete, concrete * 0.98, concrete * 0.94), 0.75).location.z = 0.03
    kerb_c = side * (off + walk + 0.08)
    _box("street_kerb", (140.0, 0.16, 0.14), (kerb_c.x, kerb_c.y, 0.07), a, (concrete * 1.1, concrete * 1.08, concrete * 1.04))
    for k in range(-14, 15):                          # dashed white line down the middle of the road
        c = road_c + along * (k * 5.0)
        _slab(f"street_line_{k}", 2.5, 0.12, c.x, c.y, a, (0.75, 0.75, 0.72), 0.5).location.z = 0.012
    placed = []
    lamps = _append(STREET_LAMPS)
    lamp = next(iter(lamps.values()), None)
    if lamp is not None:
        spacing = rng.uniform(20.0, 30.0)
        for k in range(-3, 4):
            ob = lamp if k == -3 else lamp.copy()
            if ob is not lamp:
                scene.collection.objects.link(ob)
            p = side * (off + walk - 0.4) + along * (k * spacing + rng.uniform(-2, 2))
            _place(ob, p.x, p.y, a + math.pi)
            placed.append(ob.name)
    parts = YARD_PARTS["test" if test else "train"]
    got = _append([n for group in (parts["house"], parts["shed"]) for n in group])
    beyond = off + walk + width + rng.uniform(6.0, 10.0)
    for k, ob in enumerate(got.values()):
        p = side * (beyond + rng.uniform(0, 4)) + along * (rng.uniform(-30, 30) if k else rng.uniform(-8, 8))
        _place(ob, p.x, p.y, a + math.pi + rng.uniform(-0.15, 0.15))
        placed.append(ob.name)
    # trees on the verge: the training scene's trees, or the test-only Summer Garden trees in a test street
    if test:
        garden = [ob for ob in _append_from("summer_garden", ["tree"]) if ob.type == "MESH"]
        for ob in garden:
            ob.hide_render = ob.hide_viewport = True
        sources = list({ob.data.name: ob for ob in garden}.values())
    else:
        sources = keep_trees
    spots = []
    for _ in range(rng.randint(5, 12)):
        d = rng.uniform(-30, off - 2)                 # across the road from the buildings, on the verge side
        spots.append(tuple(side * d + along * rng.uniform(-40, 40))[:2])
    if sources:
        _plant(sources, rng, spots, scale_to=9.0 if test else None)
    if test:
        for ob in _append_from("desert_highway", ["Audi R8 Spyder V10 Supercar"]):
            p = road_c - side * (width / 2 - 1.2) + along * rng.uniform(-12, 12)
            _place(ob, p.x, p.y, a + rng.choice((0, math.pi)))
            placed.append(ob.name)
    scene.view_settings.view_transform = "AgX"
    bpy.context.view_layer.update()
    return {"street": "test" if test else "train", "floor": floor_tex, "road_width_m": round(width, 2), "pavement_m": round(walk, 2),
            "pavement_from_centre_m": round(off, 2), "trees": len(spots), "parts": placed}


def street_test(seed=3):
    return street(seed, test=True)


def woodland_test(seed=3):
    """Test-only woodland: Summer Garden broadleaves on a ground the training woodland does not use."""
    scene, rng = bpy.context.scene, random.Random(seed * 17 + 9)
    trees = [ob for ob in _append_from("summer_garden", ["tree"]) if ob.type == "MESH"]
    by_mesh = {}
    for ob in trees:
        by_mesh.setdefault(ob.data.name, ob)
    sources = list(by_mesh.values())
    for ob in trees:
        ob.hide_render = ob.hide_viewport = True
    for obj in list(bpy.data.objects):
        if obj.type != "CAMERA" and obj not in trees:
            obj.hide_render = obj.hide_viewport = True
    spacing = rng.choice((4.0, 6.0, 9.0))
    floor_tex = rng.choice(("leafy_grass", "sparse_grass"))
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, 0))
    floor = bpy.context.object
    floor.name = "woodland_floor"
    floor.data.materials.append(pbr_ground(floor_tex, 2.0, "woodland_test"))
    bpy.context.view_layer.update()
    pivots = {t.name: trunk_xy(t) for t in sources}
    clearings = [(rng.uniform(-12, 12), rng.uniform(-12, 12), rng.uniform(2.5, 4.5)) for _ in range(rng.randint(1, 3))]
    n, half = 0, 40.0
    steps = int(2 * half / spacing)
    for i in range(steps + 1):
        for j in range(steps + 1):
            x = -half + i * spacing + rng.uniform(-0.35, 0.35) * spacing
            y = -half + j * spacing + rng.uniform(-0.35, 0.35) * spacing
            if any(math.hypot(x - cx, y - cy) < cr for cx, cy, cr in clearings):
                continue
            src = rng.choice(sources)
            copy = src.copy()                       # shares the mesh: Cycles instances it
            copy.hide_render = copy.hide_viewport = False
            scene.collection.objects.link(copy)
            # the garden trees are 8-26 m across; scale to a canopy of about the spacing
            width = max(src.dimensions.x, src.dimensions.y)
            scale = rng.uniform(0.8, 1.2) * min(1.0, 1.3 * spacing / width) * (src.matrix_world.to_scale().x or 1.0)
            copy.matrix_world = (Matrix.Translation((x, y, 0)) @ Matrix.Rotation(rng.uniform(0, math.tau), 4, "Z")
                                 @ Matrix.Scale(scale, 4) @ Matrix.Translation(-pivots[src.name])
                                 @ Matrix.Diagonal((*(1 / v if v else 1 for v in src.matrix_world.to_scale()), 1)) @ src.matrix_world)
            n += 1
    scene.view_settings.view_transform = "AgX"
    bpy.context.view_layer.update()
    return {"woodland": "test", "spacing_m": spacing, "floor": floor_tex, "trees": n, "kinds": len(sources),
            "clearings": len(clearings)}


COMPOSE_V33 = {"street": street, "street_test": street_test, "woodland_test": woodland_test}
