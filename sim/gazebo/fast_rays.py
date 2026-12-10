"""Ray casts for scenes with many thousands of instances (docs/SIM_PLAN.md phase 10A, step 4). Blender only.

scene.ray_cast tests every object of the scene for each ray, so in Winter Forest (over 10,000 instances: branch sprays,
snow, pebbles) one cast is slow enough that the layout's 20,000 ground casts did not finish in 20 minutes (2026-12-09).
Rays() builds one BVH tree per distinct mesh (in its own space) and keeps every instance's world box in numpy arrays;
a cast tests the boxes first, then only the trees whose boxes the ray crosses, nearest first.

Same answers as sim/shirt_render/env_common.cast(): the first rendered surface along the ray, as (point, normal,
original object), passing through objects hidden from renders and haze volumes. Nothing is changed in the scene.
"""
import math

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


class Rays:
    def __init__(self, dg, keep, cell=2.0):
        """keep(original object) -> bool: which objects rays can hit (rendered, not haze)."""
        self.trees, self.objects = {}, []
        local_box = {}
        mats, owners, seen = [], [], set()
        for inst in dg.object_instances:
            ob = inst.object
            if ob.type not in ("MESH", "CURVE", "SURFACE", "META", "FONT"):
                continue
            orig = ob.original
            if not keep(orig):
                continue
            key = (orig.name, ob.data.name if ob.data else "")
            if key not in self.trees:
                me = ob.to_mesh()
                if me is None or not len(me.polygons):
                    self.trees[key] = None
                else:
                    co = np.empty(len(me.vertices) * 3, dtype=np.float64)
                    me.vertices.foreach_get("co", co)
                    co = co.reshape(-1, 3)
                    self.trees[key] = BVHTree.FromPolygons(co.tolist(), [tuple(p.vertices) for p in me.polygons], epsilon=0.0)
                    local_box[key] = (co.min(axis=0), co.max(axis=0))
                ob.to_mesh_clear()
            if self.trees[key] is None:
                continue
            mw = np.array(inst.matrix_world, dtype=np.float64)
            ikey = (key, mw[:3].round(4).tobytes())
            if ikey in seen:                                  # the same instance listed twice (two nesting levels)
                continue
            seen.add(ikey)
            mats.append(mw)
            owners.append((key, orig))
        self.owners = owners
        self.m = np.array(mats).reshape(-1, 4, 4)
        self.inv = np.linalg.inv(self.m) if len(mats) else self.m
        lo, hi = [], []
        for (key, _), m in zip(owners, self.m):
            a, b = local_box[key]
            corners = np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])]) @ m[:3, :3].T + m[:3, 3]
            lo.append(corners.min(axis=0) - 1e-4)
            hi.append(corners.max(axis=0) + 1e-4)
        self.lo, self.hi = np.array(lo).reshape(-1, 3), np.array(hi).reshape(-1, 3)
        self.count = len(owners)
        names = sorted({o[1].name for o in owners})
        self.name_id = {n: k for k, n in enumerate(names)}
        self.owner_id = np.array([self.name_id[o[1].name] for o in owners], dtype=np.int32)
        # a 2D grid of cells, each listing the instances whose world box reaches into it; a ray walks the cells it crosses
        self.cell = cell
        self.c0 = np.floor(self.lo[:, :2].min(axis=0) / cell).astype(np.int64)
        c1 = np.floor(self.hi[:, :2].max(axis=0) / cell).astype(np.int64)
        self.shape = tuple((c1 - self.c0 + 1).tolist())
        a = np.floor(self.lo[:, :2] / cell).astype(np.int64) - self.c0
        b = np.floor(self.hi[:, :2] / cell).astype(np.int64) - self.c0
        bins = {}
        one = np.all(a == b, axis=1)
        flat = a[one, 0] * self.shape[1] + a[one, 1]
        idx = np.nonzero(one)[0]
        order = np.argsort(flat, kind="stable")
        flat, idx = flat[order], idx[order]
        starts = np.r_[0, np.nonzero(np.diff(flat))[0] + 1]
        for s, e in zip(starts, np.r_[starts[1:], len(flat)]):
            bins[int(flat[s])] = [idx[s:e]]
        for k in np.nonzero(~one)[0]:
            for i in range(a[k, 0], b[k, 0] + 1):
                for j in range(a[k, 1], b[k, 1] + 1):
                    bins.setdefault(int(i * self.shape[1] + j), []).append(np.array([k]))
        self.bins = {key: np.concatenate(v) for key, v in bins.items()}

    def _cells(self, o, d, distance):
        """(entry t, cell key) of the grid cells the ray crosses, in order (2D grid walk)."""
        c = self.cell
        i, j = (np.floor(o[:2] / c).astype(np.int64) - self.c0).tolist()
        t, out = 0.0, []
        step, nxt, delta = [], [], []
        for axis, idx in ((0, i), (1, j)):
            if d[axis] > 1e-12:
                step.append(1)
                nxt.append(((idx + self.c0[axis] + 1) * c - o[axis]) / d[axis])
                delta.append(c / d[axis])
            elif d[axis] < -1e-12:
                step.append(-1)
                nxt.append(((idx + self.c0[axis]) * c - o[axis]) / d[axis])
                delta.append(-c / d[axis])
            else:
                step.append(0)
                nxt.append(math.inf)
                delta.append(math.inf)
        nx, ny = self.shape
        while t <= distance:
            inside = 0 <= i < nx and 0 <= j < ny
            if inside:
                out.append((t, i * ny + j))
            elif (step[0] > 0 and i >= nx) or (step[0] < 0 and i < 0) or (step[1] > 0 and j >= ny) or (step[1] < 0 and j < 0) or \
                    (step[0] == 0 and not 0 <= i < nx) or (step[1] == 0 and not 0 <= j < ny):
                break                                         # leaving the grid for good
            if nxt[0] < nxt[1]:
                t, i = nxt[0], i + step[0]
                nxt[0] += delta[0]
            else:
                t, j = nxt[1], j + step[1]
                nxt[1] += delta[1]
            if t == math.inf:
                break
        return out

    def cast(self, origin, direction, distance=1e4, only=None):
        """only: a set of object names; other objects are passed through (as a loop of casts that skips them would)."""
        ids = None if only is None else np.array([self.name_id[n] for n in only if n in self.name_id], dtype=np.int32)
        o = np.array(origin, dtype=np.float64)
        d = np.array(direction, dtype=np.float64)
        d /= np.linalg.norm(d)
        best, tested = None, set()
        cells = self._cells(o, d, distance)
        for n, (t_cell, key) in enumerate(cells):
            if best is not None and best[0] < t_cell:
                break
            members = self.bins.get(key)
            if members is None:
                continue
            if tested:
                members = members[[m not in tested for m in members.tolist()]]
            tested.update(members.tolist())
            if ids is not None:
                members = members[np.isin(self.owner_id[members], ids)]
            if not len(members):
                continue
            with np.errstate(divide="ignore", invalid="ignore"):
                inv_d = np.where(d != 0, 1.0 / d, np.inf)
                t1, t2 = (self.lo[members] - o) * inv_d, (self.hi[members] - o) * inv_d
                t1 = np.where(np.isnan(t1), -np.inf, t1)
                t2 = np.where(np.isnan(t2), np.inf, t2)
            tmin = np.minimum(t1, t2).max(axis=1)
            tmax = np.maximum(t1, t2).min(axis=1)
            ok = (tmax >= np.maximum(tmin, 0.0)) & (tmin <= distance)
            best = self._test(o, d, distance, members[ok], tmin[ok], best)
        if best is None:
            return None
        return Vector(best[1]), Vector(best[2]), best[3]

    def _test(self, o, d, distance, cand, tmin, best):
        for k, tk in zip(cand[np.argsort(tmin)].tolist(), np.sort(tmin).tolist()):
            if best is not None and tk > best[0]:
                break
            m, inv = self.m[k], self.inv[k]
            lo_ = inv[:3, :3] @ o + inv[:3, 3]
            ld = inv[:3, :3] @ d
            scale = np.linalg.norm(ld)
            hit = self.trees[self.owners[k][0]].ray_cast(Vector(lo_), Vector(ld / scale), distance * scale * 1.0001 + 1e-6)
            if hit[0] is None:
                continue
            p = m[:3, :3] @ np.array(hit[0]) + m[:3, 3]
            t = float((p - o) @ d)
            if t < 0 or t > distance:
                continue
            if best is None or t < best[0]:
                n = inv[:3, :3].T @ np.array(hit[1])
                n /= max(np.linalg.norm(n), 1e-12)
                best = (t, p, n, self.owners[k][1])
        return best

    def surfaces_below(self, x, y, top, depth=12):
        """All surfaces under (x, y) from the top downwards, as env_common.surfaces_below()."""
        found, z = [], top
        for _ in range(depth):
            hit = self.cast((x, y, z), (0, 0, -1))
            if not hit:
                break
            found.append(hit)
            z = hit[0].z - 0.01
        return found


def install(rays, *modules):
    """Point the cast() and surfaces_below() of the given modules (already imported) at the fast versions."""
    for mod in modules:
        if hasattr(mod, "cast"):
            mod.cast = rays.cast
        if hasattr(mod, "surfaces_below"):
            mod.surfaces_below = rays.surfaces_below


def compare(rays, slow_cast, n, box, seed=0):
    """Cast n random rays both ways; return how many agree (same object, points within 1 mm) and the disagreements."""
    import random
    rng = random.Random(seed)
    same, differ = 0, []
    for _ in range(n):
        o = (rng.uniform(*box[0]), rng.uniform(*box[1]), rng.uniform(*box[2]))
        a = rng.uniform(0, 2 * math.pi)
        z = rng.uniform(-1, 1)
        d = (math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z)
        f, s = rays.cast(o, d, 50.0), slow_cast(o, d, 50.0)
        if (f is None and s is None) or (f is not None and s is not None and f[2].name == s[2].name and (f[0] - s[0]).length < 0.01):
            same += 1
        else:
            differ.append([o, d, None if f is None else (f[2].name, tuple(f[0])), None if s is None else (s[2].name, tuple(s[0]))])
    return same, differ
