"""One ray-cast structure for the camera-spot search, built once per process (render speed plan step 3).

env_common.cast asks Blender's scene.ray_cast, which tests every object in the scene for every ray; in a scene with
thousands of scattered objects (Winter Forest: about 11,000) the camera-spot search, which casts thousands of rays a
still, spends most of a still's time there. This gathers the triangles of every solid, rendered object once (people,
volumes and hidden objects left out), in world space, into one mathutils BVH tree, and answers the search's rays from
it. The labels' own ray casts (env_render.project, which must see the people) still use scene.ray_cast.

A mesh repeated many times whose copies would add more than REPEAT_BUDGET triangles (scattered snow lumps, bushes) goes
in as its bounding box instead (REPEAT_SHAPE "box", version 3.2), or as a stack of boxes, one per slice of its height
("stack", version 3.3): the search then treats it as a little larger than it is, never smaller, so a spot it accepts is
still clear. If the whole tree would pass TOTAL_BUDGET triangles the caster is not built and the search falls
back to scene.ray_cast (built_ok False).
Built after the scene is composed and before people are placed; weather's rain and snow streaks, added later, are not
in it (the search never needed them). A search may pick a slightly different spot than with scene.ray_cast: a change of
generator (version 3.2 on).
"""
import time

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from env_common import DOWN, volume_only

SOLID = ("MESH", "CURVE", "SURFACE", "META", "FONT")
REPEAT_BUDGET = 1_500_000
TOTAL_BUDGET = 16_000_000
REPEAT_SHAPE = "box"          # "box": one bounding box (version 3.2); "stack": a box per height slice (version 3.3)
STACK_SLICES = 10
STACK_MAX_COPIES = 5000        # stack only meshes placed up to this many times (woodland trees: about 300); scattered
                               # meshes (Winter Forest: 826,705 copies) keep one box, or the tree would pass TOTAL_BUDGET
SMALL_M = 0.25                # a scattered copy smaller than this in every direction is left out of the search's tree
BOX_TRIS = np.array([[0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5],
                     [2, 3, 7], [2, 7, 6], [3, 0, 4], [3, 4, 7]], np.int64)


class StaticCaster:
    def __init__(self):
        t0 = time.time()
        dg = bpy.context.evaluated_depsgraph_get()
        meshes, count, placed, sizes, skipped = {}, {}, [], {}, 0
        self.objects, index_of = [], {}
        for inst in dg.object_instances:
            ob = inst.object
            if ob.type not in SOLID:
                continue
            orig = ob.original if ob.original else ob
            if orig.hide_render or orig.get("person") is not None or volume_only(orig):
                continue
            key = ob.data.as_pointer() if ob.data is not None else ob.as_pointer()
            if key not in meshes:
                meshes[key] = self._mesh(ob)
            if meshes[key] is None:
                continue
            m = np.array(inst.matrix_world, dtype=np.float64)
            if inst.is_instance:                       # small scattered things (twigs, flakes, pebbles) do not block a camera
                size = sizes.get(key)
                if size is None:
                    co = meshes[key][0]
                    size = sizes[key] = co.max(0) - co.min(0)
                if float(np.max(size * np.linalg.norm(m[:3, :3], axis=0))) < SMALL_M:
                    skipped += 1
                    continue
            count[key] = count.get(key, 0) + 1
            if orig.name not in index_of:
                index_of[orig.name] = len(self.objects)
                self.objects.append(orig)
            placed.append((key, m, index_of[orig.name]))
        boxed = set()
        for key, (co, tri) in ((k, v) for k, v in meshes.items() if v is not None):
            if count.get(key, 0) > 1 and len(tri) * count[key] > REPEAT_BUDGET:
                stack = REPEAT_SHAPE == "stack" and count[key] <= STACK_MAX_COPIES
                meshes[key] = self._stack(co) if stack else self._box(co.min(0), co.max(0))
                boxed.add(key)
        total = sum(len(meshes[k][1]) for k, _, _ in placed)
        self.stats = {"objects": len(self.objects), "instances": len(placed), "small_instances_left_out": skipped,
                      "boxed_meshes": len(boxed), "triangles": int(total)}
        self.built_ok = total <= TOTAL_BUDGET
        if not self.built_ok:
            self.stats["build_s"] = round(time.time() - t0, 1)
            self.stats["note"] = "over the triangle budget: the search uses scene.ray_cast"
            return
        verts = np.empty((sum(len(meshes[k][0]) for k, _, _ in placed), 3))
        tris = np.empty((total, 3), np.int64)
        self.owner = np.empty(total, np.int32)
        v0 = t_0 = 0
        for key, m, owner in placed:
            co, tri = meshes[key]
            verts[v0:v0 + len(co)] = co @ m[:3, :3].T + m[:3, 3]
            tris[t_0:t_0 + len(tri)] = tri + v0
            self.owner[t_0:t_0 + len(tri)] = owner
            v0 += len(co)
            t_0 += len(tri)
        self.tree = BVHTree.FromPolygons(verts.tolist(), tris.tolist(), all_triangles=True)
        self.stats["build_s"] = round(time.time() - t0, 1)

    @staticmethod
    def _box(lo, hi):
        box = np.array([[lo[0], lo[1], lo[2]], [hi[0], lo[1], lo[2]], [hi[0], hi[1], lo[2]], [lo[0], hi[1], lo[2]],
                        [lo[0], lo[1], hi[2]], [hi[0], lo[1], hi[2]], [hi[0], hi[1], hi[2]], [lo[0], hi[1], hi[2]]])
        return box, BOX_TRIS

    @staticmethod
    def _stack(co):
        """Boxes around the mesh, one per slice of its height (in the mesh's own axes; up is +Z for the scenes' trees): a
        tree becomes a thin column of trunk boxes under wide canopy boxes. Each box spans every vertex of its slice, so the
        stand-in is never smaller than the mesh, but the search can see between trunks (found 2026-12-09: with one box per
        tree, woodland at 3 m spacing left no camera place at all)."""
        lo_z, hi_z = float(co[:, 2].min()), float(co[:, 2].max())
        edges = np.linspace(lo_z, hi_z, STACK_SLICES + 1)
        verts, tris = [], []
        for k in range(STACK_SLICES):
            sel = co[(co[:, 2] >= edges[k]) & (co[:, 2] <= edges[k + 1])]
            if not len(sel):
                continue
            lo, hi = sel.min(0), sel.max(0)
            lo[2], hi[2] = edges[k], edges[k + 1]
            box, bt = StaticCaster._box(lo, hi)
            tris.append(bt + 8 * len(verts))
            verts.append(box)
        return np.concatenate(verts), np.concatenate(tris)

    @staticmethod
    def _mesh(ob):
        try:
            mesh = ob.to_mesh()
        except RuntimeError:
            return None
        if mesh is None or not len(mesh.polygons):
            ob.to_mesh_clear()
            return None
        mesh.calc_loop_triangles()
        co = np.empty(len(mesh.vertices) * 3, np.float32)
        mesh.vertices.foreach_get("co", co)
        tri = np.empty(len(mesh.loop_triangles) * 3, np.int64)
        mesh.loop_triangles.foreach_get("vertices", tri)
        ob.to_mesh_clear()
        return co.reshape(-1, 3).astype(np.float64), tri.reshape(-1, 3)

    def cast(self, origin, direction, distance=1e4):
        """First solid, rendered surface along a ray: (point, normal, object) or None, as env_common.cast."""
        direction = Vector(direction)
        if direction.length == 0:
            return None
        loc, normal, index, dist = self.tree.ray_cast(Vector(origin), direction.normalized(), distance)
        if loc is None:
            return None
        return loc, normal, self.objects[int(self.owner[index])]    # the face normal as stored, as scene.ray_cast gives it

    def surfaces_below(self, x, y, top, depth=12):
        found, z = [], top
        for _ in range(depth):
            hit = self.cast((x, y, z), DOWN)
            if not hit:
                break
            found.append(hit)
            z = hit[0].z - 0.01
        return found


class PeopleCaster:
    """The people shown in one still, as one small tree (built per still after posing): with the scene's static tree it
    answers env_render.project's visibility probes, which scene.ray_cast answered slowly in scenes with many objects."""

    def __init__(self, objects):
        dg = bpy.context.evaluated_depsgraph_get()
        verts, tris, self.owner = [], [], []
        base = 0
        for ob in objects:
            if ob.type != "MESH" or ob.hide_render:
                continue
            ev = ob.evaluated_get(dg)
            mesh = ev.to_mesh()
            mesh.calc_loop_triangles()
            co = np.empty(len(mesh.vertices) * 3, np.float64)
            mesh.vertices.foreach_get("co", co)
            tri = np.empty(len(mesh.loop_triangles) * 3, np.int64)
            mesh.loop_triangles.foreach_get("vertices", tri)
            m = np.array(ev.matrix_world, dtype=np.float64)
            verts.append(co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
            tris.append(tri.reshape(-1, 3) + base)
            self.owner += [ob.get("person")] * (len(tri) // 3)
            base += len(co) // 3
            ev.to_mesh_clear()
        self.tree = BVHTree.FromPolygons(np.vstack(verts).tolist(), np.vstack(tris).tolist(), all_triangles=True) if verts else None

    def first_person(self, origin, direction, distance):
        if self.tree is None:
            return None, None
        loc, _, index, dist = self.tree.ray_cast(Vector(origin), Vector(direction).normalized(), distance)
        return (self.owner[index], dist) if loc is not None else (None, None)
