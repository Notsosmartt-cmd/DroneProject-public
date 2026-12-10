"""Things worn or carried: a cap, a beanie, a backpack, a bag on a strap across the chest, a bag in one hand.

Built from simple shapes on the person's own body (rest pose, metres, facing -Y), skinned to one bone each through the
same `_attach` path as the person's other parts, so they move with the pose and count as that person in the
identification pass: they hide whatever print is behind them, and the label rule sees only the print left visible.

    import accessories
    made = accessories.wear(person, "strap", rng)     # list of the new objects (already in person.objects)
    accessories.show(person, set())                    # hide them all again (each still draws its own set)
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

from people import ARM, material

KINDS = ("cap", "beanie", "backpack", "strap", "handbag")
COLOURS = [(30, 30, 32), (60, 58, 54), (120, 30, 32), (40, 60, 40), (150, 120, 70), (190, 190, 185), (30, 50, 90),
           (200, 90, 30), (90, 70, 50), (20, 20, 22)]


def _points(person, select):
    return [v.co for v, k, b in zip(person.mesh.vertices, person.keep, person.bone_of) if k and select(v.co, b)]


def _surface(person):
    """Points on the outside of the clothed torso, in metres: the body (arms left out) and the top over it (the shirt
    stands off the body by up to a fifth of its girth, so anything worn over it must sit on the top, not the skin).
    Rest pose: the arms are out to the sides, so the top's sleeves do not reach the torso's x range."""
    cached = getattr(person, "_surface_pts", None)
    if cached is None:
        cached = _points(person, lambda c, b: not b.startswith(ARM))
        top = getattr(person, "top", None)
        if top is not None and top.type == "MESH":
            cached = cached + [person.place(v.co) for v in top.data.vertices]
        person._surface_pts = cached
    return cached


def _torso_section(person, z, x_lo=-0.25, x_hi=0.25, band=0.02):
    """Front (min y) and back (max y) of the clothed torso at height z, for x in [x_lo, x_hi]."""
    pts = [c for c in _surface(person) if abs(c.z - z) < band and x_lo <= c.x <= x_hi]
    if not pts:
        return None
    return min(p.y for p in pts), max(p.y for p in pts), min(p.x for p in pts), max(p.x for p in pts)


def _bm_to_object(person, name, bm, bone, rgb, rough=0.8, weave=0.3):
    """Skin every vertex to one bone and attach the mesh to the person."""
    deform = bm.verts.layers.deform.verify()
    g = person.groups.index(bone)
    for v in bm.verts:
        v[deform][g] = 1.0
    mesh = bpy.data.meshes.new(f"{person.name}_{name}")
    bm.to_mesh(mesh)
    bm.free()
    mat = material(f"{person.name}_{name}", rgb, rough=rough, weave=weave)
    mesh.materials.append(mat)
    for poly in mesh.polygons:
        poly.use_smooth = True
    obj = person._attach(name, mesh)
    obj["accessory"] = name
    return obj


def _ribbon(bm, path, width, offset_axis):
    """A strip of quads along path (list of Vectors), width along offset_axis (unit Vector, roughly square to the path)."""
    left = [bm.verts.new(p - offset_axis * width / 2) for p in path]
    right = [bm.verts.new(p + offset_axis * width / 2) for p in path]
    for i in range(len(path) - 1):
        bm.faces.new((left[i], left[i + 1], right[i + 1], right[i]))


def _head(person):
    h = person.spec["height"]
    pts = _points(person, lambda c, b: c.z > h - 0.16 and b.startswith(("head", "jaw", "eye", "oculi", "temporalis", "special")))
    if not pts:
        pts = _points(person, lambda c, b: c.z > h - 0.16)
    xs, ys = [p.x for p in pts], [p.y for p in pts]
    return Vector(((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, h)), (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2


def cap(person, rng, rgb, beanie=False):
    centre, rx, ry = _head(person)
    pad = 0.016 if beanie else 0.012
    rz = 0.105 if beanie else 0.095
    zc = centre.z - rz + 0.012
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=1.0)
    for v in bm.verts:
        v.co = Vector((centre.x + v.co.x * (rx + pad), centre.y + v.co.y * (ry + pad), zc + v.co.z * rz))
    cut = zc - (0.035 if beanie else 0.0)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < cut], context="VERTS")
    if not beanie:            # brim: a flat half ring in front, tipped down a little
        ring = 14
        inner, outer = [], []
        for k in range(ring + 1):
            a = math.pi + math.pi * k / ring                     # front half (-Y)
            ci = Vector((centre.x + math.cos(a) * (rx + pad), centre.y + math.sin(a) * (ry + pad), cut + 0.004))
            reach = rng.uniform(0.055, 0.075) * (0.3 + 0.7 * abs(math.sin(a)))
            co = Vector((centre.x + math.cos(a) * (rx + pad + reach * 0.4), centre.y + math.sin(a) * (ry + pad + reach), cut - 0.012))
            inner.append(bm.verts.new(ci))
            outer.append(bm.verts.new(co))
        for k in range(ring):
            bm.faces.new((inner[k], inner[k + 1], outer[k + 1], outer[k]))
    return [_bm_to_object(person, "beanie" if beanie else "cap", bm, "head", rgb, rough=0.85, weave=0.6)]


def backpack(person, rng, rgb):
    sh = person.joint("upperarm01.L").z
    zc = sh - rng.uniform(0.17, 0.22)
    sec = _torso_section(person, zc, -0.14, 0.14)
    if sec is None:
        return []
    w, h, d = rng.uniform(0.27, 0.34), rng.uniform(0.36, 0.46), rng.uniform(0.11, 0.17)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=0.18, segments=3, affect="EDGES")
    for v in bm.verts:
        v.co = Vector((v.co.x * w, sec[1] + 0.012 + d / 2 + v.co.y * d, zc - 0.03 + v.co.z * h))
    made = [_bm_to_object(person, "backpack", bm, "spine03", rgb, rough=0.7, weave=0.4)]
    # two straps over the shoulders, down the front to under the arms
    bm = bmesh.new()
    for side in (1, -1):
        x = side * rng.uniform(0.07, 0.10)
        top = max((c.z for c in _surface(person) if abs(c.x - x) < 0.025 and c.z < sh + 0.12), default=sh + 0.05)
        path = []
        for z in [zc + h / 2 - 0.05, top - 0.03]:
            s = _torso_section(person, z, x - 0.03, x + 0.03)
            if s:
                path.append(Vector((x, s[1] + 0.012, z)))
        path.append(Vector((x, (sec[0] + sec[1]) / 2, top + 0.012)))
        for z in [top - 0.03, sh - 0.08, sh - 0.16, sh - 0.24]:
            s = _torso_section(person, z, x - 0.03, x + 0.03)
            if s:
                path.append(Vector((x * (1.0 + 0.3 * (top - z)), s[0] - 0.008, z)))
        if len(path) >= 3:
            _ribbon(bm, path, 0.045, Vector((1, 0, 0)))
    if bm.verts:
        made.append(_bm_to_object(person, "backpack_straps", bm, "spine03", tuple(int(c * 0.7) for c in rgb), rough=0.7))
    else:
        bm.free()
    return made


def strap(person, rng, rgb):
    """A bag's strap from one shoulder across the chest to the other hip, round the back, and the bag at the hip."""
    side = rng.choice((1, -1))
    sh = person.joint("upperarm01.L").z
    hip = person.joint("upperleg01.L").z + 0.06
    start = Vector((side * 0.10, 0, sh + 0.04))
    end = Vector((-side * 0.17, 0, hip))
    bm = bmesh.new()
    for face in (0, 1):                      # 0 front (min y), 1 back (max y)
        path = []
        for k in range(13):
            f = k / 12
            p = start.lerp(end, f)
            s = _torso_section(person, p.z, p.x - 0.03, p.x + 0.03)
            if s is None:
                continue
            y = s[0] - 0.009 if face == 0 else s[1] + 0.009
            path.append(Vector((p.x, y, p.z)))
        across = (end - start).cross(Vector((0, 1, 0))).normalized()
        if len(path) >= 3:
            _ribbon(bm, path, rng.uniform(0.03, 0.05), across)
    made = []
    if bm.verts:
        made.append(_bm_to_object(person, "strap", bm, "spine02", tuple(int(c * 0.8) for c in rgb), rough=0.75))
    else:
        bm.free()
    s = _torso_section(person, hip, -0.3, 0.3)
    if s:
        w, h, d = rng.uniform(0.18, 0.26), rng.uniform(0.14, 0.20), rng.uniform(0.06, 0.09)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=0.12, segments=2, affect="EDGES")
        x = -side * (abs(s[3] if side < 0 else s[2]) + d / 2 + 0.005)
        for v in bm.verts:
            v.co = Vector((x + v.co.x * d, (s[0] + s[1]) / 2 + v.co.y * w, hip - 0.08 + v.co.z * h))
        made.append(_bm_to_object(person, "strap_bag", bm, "spine01", rgb, rough=0.7, weave=0.4))
    return made


def handbag(person, rng, rgb):
    s = rng.choice("LR")
    wrist = person.joint(f"wrist.{s}")
    w, h, d = rng.uniform(0.22, 0.32), rng.uniform(0.18, 0.28), rng.uniform(0.07, 0.11)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=0.1, segments=2, affect="EDGES")
    for v in bm.verts:
        v.co = Vector((wrist.x + v.co.x * d, wrist.y + v.co.y * w, wrist.z - 0.10 - h / 2 + v.co.z * h))
    return [_bm_to_object(person, "handbag", bm, f"wrist.{s}", rgb, rough=0.6, weave=0.2)]


def wear(person, kind, rng, rgb=None):
    """Make one accessory on this person (once; later calls reuse it) and return its objects."""
    have = getattr(person, "accessories", None)
    if have is None:
        have = person.accessories = {}
    if kind not in have:
        rgb = rgb or rng.choice(COLOURS)
        if kind in ("cap", "beanie"):
            have[kind] = cap(person, rng, rgb, beanie=kind == "beanie")
        elif kind == "backpack":
            have[kind] = backpack(person, rng, rgb)
        elif kind == "strap":
            have[kind] = strap(person, rng, rgb)
        elif kind == "handbag":
            have[kind] = handbag(person, rng, rgb)
        else:
            raise ValueError(kind)
    return have[kind]


def show(person, kinds):
    """Show only the accessories in kinds on this person (the person itself must be shown too)."""
    for kind, objs in getattr(person, "accessories", {}).items():
        for obj in objs:
            obj.hide_render = obj.hide_viewport = kind not in kinds
