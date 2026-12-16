"""Solid things in front of a person (data version 3.6, row 9; wiki problem C19): a post, a rail, a slide's edge, a trunk.

Plain shapes, built once per process and then moved and hidden as people are. The identification pass (env_common.id_pass)
already cuts out everything that is not a person, so a prop in front hides the person there without a change to it.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from people import linear

KINDS = ("post", "rail", "slide", "trunk")
PAINT = [(200, 90, 40), (40, 90, 160), (190, 160, 40), (90, 94, 98), (150, 152, 155), (60, 100, 70), (120, 40, 40), (225, 225, 220)]
WOOD = [(92, 74, 58), (120, 100, 80), (70, 62, 54), (140, 128, 112)]


class Occluders:
    def __init__(self):
        self.obj = {}
        for kind in KINDS:
            mesh = bpy.data.meshes.new(f"occ_{kind}")
            ob = bpy.data.objects.new(f"occ_{kind}", mesh)
            mat = bpy.data.materials.new(f"occ_{kind}")
            mat.use_nodes = True
            mesh.materials.append(mat)
            bpy.context.scene.collection.objects.link(ob)
            ob.hide_render = ob.hide_viewport = True
            self.obj[kind] = ob

    def hide(self):
        for ob in self.obj.values():
            ob.hide_render = ob.hide_viewport = True

    def _shape(self, kind, rng, part_z):
        """A mesh standing on z = 0, wide along x; part_z is the height of the sight line it should cut."""
        bm = bmesh.new()

        def cyl(r, depth, matrix):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=r, radius2=r, depth=depth, matrix=matrix)

        if kind == "post":
            r, h = rng.uniform(0.025, 0.075), max(rng.uniform(1.6, 2.8), part_z + 0.5)
            cyl(r, h, Matrix.Translation((0, 0, h / 2)))
            size = {"thick_m": round(2 * r, 3)}
        elif kind == "trunk":
            r, h = rng.uniform(0.075, 0.20), max(rng.uniform(3.0, 5.0), part_z + 1.0)
            bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=r * 1.15, radius2=r * 0.9, depth=h,
                                  matrix=Matrix.Translation((0, 0, h / 2)) @ Matrix.Rotation(rng.uniform(-0.06, 0.06), 4, "Y"))
            for v in bm.verts:
                v.co.x += rng.uniform(-0.1, 0.1) * r
                v.co.y += rng.uniform(-0.1, 0.1) * r
            size = {"thick_m": round(2 * r, 3)}
        elif kind == "rail":
            r, bars, width = rng.uniform(0.01, 0.03), rng.randint(1, 3), rng.uniform(1.6, 3.0)
            for b in range(bars):
                z = max(0.15, part_z - 0.22 * b)
                cyl(r, width, Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
            for x in (-width / 2, width / 2):
                cyl(r * 1.4, part_z + 0.05, Matrix.Translation((x, 0, (part_z + 0.05) / 2)))
            size = {"thick_m": round(2 * r, 3), "bars": bars}
        else:                                   # slide: a curved board seen from its side
            deep, width, steps = rng.uniform(0.12, 0.30), rng.uniform(2.6, 4.5), 16
            rise = rng.uniform(0.3, 0.8) * rng.choice((-1, 1))
            rows = []
            for k in range(steps + 1):
                u = k / steps
                z = part_z + rise * (u - 0.5) + 0.12 * math.sin(math.pi * u)
                rows.append([bm.verts.new((width * (u - 0.5), y, z + dz)) for y, dz in ((-0.03, 0), (0.03, 0), (0.03, deep), (-0.03, deep))])
            for a, b in zip(rows, rows[1:]):
                for k in range(4):
                    bm.faces.new((a[k], b[k], b[(k + 1) % 4], a[(k + 1) % 4]))
            bm.faces.new(rows[0][::-1])
            bm.faces.new(rows[-1])
            for k in (1, steps - 1):                # it stands on two legs
                top = max(0.1, sum(v.co.z for v in rows[k]) / 4)
                cyl(0.03, top, Matrix.Translation((rows[k][0].co.x, 0, top / 2)))
            size = {"thick_m": round(deep, 3)}
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        for f in bm.faces:
            f.smooth = len(f.verts) == 4 and kind != "slide"
        return bm, size

    def put(self, rng, eye, points, ground_at, kind=None, want=(0.10, 0.60), tries=40):
        """Stand a prop between the camera and a person. points: world points on the person, for the cover.
        Returns {"prop", "cover_rays", ...} or None when no place gives a cover inside `want` (rays, not pixels)."""
        self.hide()
        kind = kind or rng.choice(KINDS)
        ob = self.obj[kind]
        low, high = min(p.z for p in points), max(p.z for p in points)
        mid = sum((Vector((p.x, p.y, 0)) for p in points), Vector()) / len(points)
        flat = Vector((eye.x - mid.x, eye.y - mid.y, 0))
        reach = flat.length
        toward = flat.normalized()
        side = Vector((-toward.y, toward.x, 0))
        for _ in range(tries):
            d = rng.uniform(0.3, min(1.5, 0.45 * reach)) if 0.45 * reach > 0.3 else 0.3
            part = rng.uniform(0.25, 0.85)                        # legs to chest
            aim_z = low + part * (high - low)
            spot = mid + toward * d + side * rng.uniform(-0.28, 0.28)
            floor = ground_at(spot.x, spot.y, low)
            if floor is None:
                continue
            sight = aim_z + (eye.z - aim_z) * d / reach - floor   # where the line from the camera to that part passes here
            if not 0.2 < sight < 3.0:
                continue
            bm, size = self._shape(kind, rng, sight)
            matrix = Matrix.Translation((spot.x, spot.y, floor)) @ Matrix.Rotation(math.atan2(side.y, side.x) + rng.uniform(-0.3, 0.3), 4, "Z")
            world = bm.copy()
            world.transform(matrix)
            tree = BVHTree.FromBMesh(world)
            world.free()
            hit = sum(tree.ray_cast(eye, (p - eye).normalized(), (p - eye).length - 0.02)[0] is not None for p in points) / len(points)
            if want[0] <= hit <= want[1]:
                bm.to_mesh(ob.data)
                bm.free()
                ob.matrix_world = matrix
                bsdf = ob.data.materials[0].node_tree.nodes["Principled BSDF"]
                bsdf.inputs["Base Color"].default_value = (*linear(rng.choice(WOOD if kind == "trunk" else PAINT)), 1)
                bsdf.inputs["Roughness"].default_value = rng.uniform(0.75, 0.95) if kind == "trunk" else rng.uniform(0.3, 0.7)
                ob.hide_render = ob.hide_viewport = False
                return {"prop": kind, "cover_rays": round(hit, 2), "in_front_m": round(d, 2), **size}
            bm.free()
        return None
