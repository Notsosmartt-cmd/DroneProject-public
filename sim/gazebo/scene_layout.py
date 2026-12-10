"""Write the layout of a Blender scene for its Gazebo copy (docs/SIM_PLAN.md, phase 10A, step 1).

    blender -b --disable-autoexec sim/environments/<scene>/scene.blend --python sim/gazebo/scene_layout.py -- [--topdown]

The scene is set up the way the renders set it up (sim/shirt_render/env_test.py): the composer for scenes that are
built in memory (Grass and trees), then the render's density in the viewport where env_scenes.py asks for it.
Nothing is saved to the scene. Output: sim/environments/<scene>/layout.json (that folder is not in git).

What the layout holds, all in the scene's own (Blender) coordinates, metres:
  search_box  the area the renders use (env_scenes.py)
  ground      heights on a 0.5 m grid over the search box plus 10 m, from down-casts onto the scene's ground objects;
              a flat scene is written as a plane
  trees       every evaluated instance taller than 3 m, scattered ones included. Each has its trunks (centre and
              radius from the mesh between 0.2 and 1.2 m above the ground), the height of the lowest branch, one
              crown cylinder, and "shapes": upright cylinders, one or more per height slice, that together enclose
              the whole mesh. The slices are 0.5 m up to 6 m and 2 m above that
  boxes       every other instance that rises more than 0.2 m above the ground, as a box turned about the vertical
  standable   where a person fits, by the same rule the renders use, on a 0.5 m grid over the search box
  launch      a standable point with open air above it, nearest the middle of the search box. The Gazebo world has
              its origin there
  frame       offset: add it to a Gazebo position to get the Blender position

Every radius has 0.1 m added: meshes are sampled every 0.1 m along their faces, and dense meshes are thinned to one
point per 3 cm cell, so a shape always encloses what it stands for.

Scenes listed in LAYOUT_RULES with "scan" (City) are read another way, because many of their objects are merged meshes
(all the lamp posts of a street in one object, flags, logs, fences) and their tall things are buildings, not trees:
every object's sampled points are put into 0.5 m columns, each column keeps the height span of the object's points in
it (from 0.2 m above the ground up), and neighbouring columns with the same span are joined into boxes. Space under a
lamp arm or an arch stays open; a building's inside is filled. Not handled yet: objects that are not meshes in the
other scenes (counted in left_out), and Desert Highway's single huge mesh.
"""
import argparse
import json
import math
import sys
import time
from collections import Counter
from pathlib import Path

import bpy
import numpy as np

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "sim" / "shirt_render"))
from env_common import cast, daylight, match_render, render_to, setup_cycles, surfaces_below, volume_only  # noqa: E402
from env_compose import COMPOSE  # noqa: E402
from env_scenes import SCENES  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--out", default="layout.json", help="file name beside scene.blend")
ap.add_argument("--cell", type=float, default=0.5, help="ground and standable grid spacing, metres")
ap.add_argument("--pad", type=float, default=10.0, help="ground grid reaches this far past the search box")
ap.add_argument("--tree-height", type=float, default=3.0, help="anything taller is sliced like a tree")
ap.add_argument("--low", type=float, default=0.2, help="things that rise less than this above the ground are left out")
ap.add_argument("--merge", type=float, default=0.25, help="join slices of one tree when that costs less than this in radius")
ap.add_argument("--topdown", action="store_true", help="also render top-down views (whole scene, and cut at 1.2 m if flat)")
ap.add_argument("--top-pixels", type=int, default=1600)
ap.add_argument("--samples", type=int, default=24)
ap.add_argument("--gpu", action="store_true", help="render the top-down views on the graphics card, as the training renders do")
ap.add_argument("--threads", type=int, default=8, help="processor threads for the top-down views")
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

SLACK = 0.1                 # added to every radius: sampling spacing and thinning of dense meshes
SPACING = 0.1               # sample big faces this often, metres
SCAN = 0.5                  # column size and height step of the scan (LAYOUT_RULES "scan"), metres
# How a scene's things are read, where the default (tall things are trees, the rest one box per object) does not fit.
# These are choices for the Gazebo copy only; the renders do not use them. (docs/SIM_PLAN.md phase 10A, step 4)
LAYOUT_RULES = {
    # City: buildings up to 25 m, merged meshes (lamp posts, flags, logs, fences); no trees
    # (ground_from_top: BASE has raised parts 4 to 12 m up, above where the down-casts start; read the top surface)
    # (ground_cell 0.25: at 0.5 m a stair and a kerb on its raised parts put the ground 0.33 m off at one check point)
    # (scan_column 1.0, scan_step 1.0: 0.5 m columns gave 4,594 boxes and 0.62 of real time in flight; physics was the
    #  limit: 1.00 with no collisions, 0.99 without the 1,260 boxes under 1 m; 1 m columns are estimated at about 2,000)
    "city_day": {"scan": True, "fast_rays": True, "ground_from_top": True, "ground_cell": 0.25, "scan_column": 1.0, "scan_step": 1.0},
    # Winter Forest: each tree is a thin trunk (Cylinder, Cylinder.001: 173 instances, 2.7 to 6.3 m) plus branch sprays that
    # are separate instances of three curve objects made into meshes by geometry nodes (3,114 instances, each with its
    # origin within 0.61 m of a trunk, 0.7 to 5.9 m above its foot; measured 2026-12-09). The sprays are joined to their
    # nearest trunk so the tree is sliced as one. Plane.006 and Plane.007 (1,857 instances each) are the snow the
    # particle emitter Plane.008 scatters; the emitter itself is not drawn.
    "winter_forest": {"attach": {"to": ["Cylinder", "Cylinder.001"], "parts": ["BézierCurve", "BézierCurve.001", "BézierCurve.002"],
                                 "reach": 1.0},
                      "skip": ["Plane.006", "Plane.007", "Plane.008"], "fast_rays": True},
}
NAME = Path(bpy.data.filepath).parent.name
CFG = SCENES[NAME]
RULES = LAYOUT_RULES.get(NAME, {})
SCAN = RULES.get("scan_column", SCAN)           # column size of the scan, metres
SCAN_STEP = RULES.get("scan_step", SCAN)        # columns whose spans round to the same steps of this are joined
OUT = Path(bpy.data.filepath).parent
GROUND = set(CFG["ground"])
start = time.time()

scene = bpy.context.scene
if bpy.context.object and bpy.context.object.mode != "OBJECT":
    bpy.ops.object.mode_set(mode="OBJECT")
scene.frame_set(scene.frame_current)
if CFG.get("compose"):
    COMPOSE[CFG["compose"]]()
replaced = match_render() if CFG["match"] else None
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
print(f"LAYOUT {NAME}: scene ready in {time.time() - start:.1f} s", flush=True)
RAYS = None
if RULES.get("fast_rays"):                    # sim/gazebo/fast_rays.py: same answers as env_common.cast, much faster here
    sys.path.insert(0, str(REPO / "sim" / "gazebo"))
    import env_common  # noqa: E402
    from fast_rays import Rays, compare  # noqa: E402
    t = time.time()
    RAYS = Rays(dg, lambda o: not (o.hide_render or volume_only(o)))
    print(f"LAYOUT fast rays: {RAYS.count} instances, {len(RAYS.trees)} meshes, {time.time() - t:.1f} s", flush=True)
    t = time.time()
    agree, differ = compare(RAYS, env_common.cast, 100, (CFG["x"], CFG["y"], (CFG["z"][0], CFG["z"][1] + 8)))
    print(f"LAYOUT fast rays against scene.ray_cast: {agree} of 100 random rays agree, {time.time() - t:.1f} s for both; "
          f"differ: {differ[:5]}", flush=True)
    cast, surfaces_below = RAYS.cast, RAYS.surfaces_below


# ---------- ground ----------
ZLO, ZHI = CFG["z"]
TOP = ZHI + 60
CELL = args.cell
GCELL = RULES.get("ground_cell", CELL)          # ground grid spacing (City: finer, for its steps and kerbs)
GX0, GY0 = CFG["x"][0] - args.pad, CFG["y"][0] - args.pad
NX = int(round((CFG["x"][1] + args.pad - GX0) / GCELL)) + 1
NY = int(round((CFG["y"][1] + args.pad - GY0) / GCELL)) + 1


def ground_height(x, y):
    """Height of the scene's ground object under (x, y), or None. Looks down from just above the search box's height
    range (under most crowns), then from the top, passing through anything that is not ground; where foliage is
    too dense for that (hundreds of needles in the way), it looks up from below the ground instead. With fast rays the
    cast skips everything but the ground objects directly (same answer, no limit on how many things are in the way:
    Winter Forest had two grid points inside the search box where the stepping casts gave up)."""
    if RAYS is not None:
        for z, way in ((TOP, -1), (ZLO - 3.0, 1)) if RULES.get("ground_from_top") else ((ZHI + 2.0, -1), (TOP, -1), (ZLO - 3.0, 1)):
            hit = RAYS.cast((x, y, z), (0, 0, way), (z - (ZLO - 3.0) if way < 0 else TOP - z) + 0.01, only=GROUND)
            if hit:
                return hit[0].z
        return None
    for z, way, steps in ((ZHI + 2.0, -1, 60), (TOP, -1, 120), (ZLO - 3.0, 1, 60)):
        for _ in range(steps):
            hit = cast((x, y, z), (0, 0, way), (z - (ZLO - 3.0) if way < 0 else TOP - z) + 0.01)
            if not hit:
                break
            if hit[2].name in GROUND:
                return hit[0].z
            z = hit[0].z + way * 0.01
    return None


t = time.time()
grid = np.full((NX, NY), np.nan)
for i in range(NX):
    for j in range(NY):
        z = ground_height(GX0 + i * GCELL, GY0 + j * GCELL)
        if z is not None:
            grid[i, j] = z
have = ~np.isnan(grid)
if not have.any():
    raise SystemExit("no ground found: check the ground objects in env_scenes.py")
relief = float(np.nanmax(grid) - np.nanmin(grid))
flat = bool(relief < 0.05)
filled = grid.copy()                         # holes take the nearest height, for looking heights up only
while np.isnan(filled).any():
    nan = np.isnan(filled)
    pad = np.pad(filled, 1, constant_values=np.nan)
    near = np.stack([pad[:-2, 1:-1], pad[2:, 1:-1], pad[1:-1, :-2], pad[1:-1, 2:]])
    count = (~np.isnan(near)).sum(axis=0)
    mean = np.nansum(near, axis=0) / np.maximum(count, 1)
    take = nan & (count > 0)
    filled[take] = mean[take]
print(f"LAYOUT ground: {NX} x {NY} points, {int(have.sum())} on the ground, relief {relief:.2f} m, "
      f"{'flat' if flat else 'grid'}, {time.time() - t:.1f} s", flush=True)


def ground_at(x, y):
    """Ground height from the grid (holes filled), or None outside it. Accepts arrays."""
    fx, fy = (np.asarray(x, dtype=np.float64) - GX0) / GCELL, (np.asarray(y, dtype=np.float64) - GY0) / GCELL
    inside = (fx >= 0) & (fx <= NX - 1) & (fy >= 0) & (fy <= NY - 1)
    i = np.clip(np.floor(fx).astype(int), 0, NX - 2)
    j = np.clip(np.floor(fy).astype(int), 0, NY - 2)
    u, v = np.clip(fx - i, 0, 1), np.clip(fy - j, 0, 1)
    z = (filled[i, j] * (1 - u) * (1 - v) + filled[i + 1, j] * u * (1 - v) + filled[i, j + 1] * (1 - u) * v + filled[i + 1, j + 1] * u * v)
    return np.where(inside, z, np.nan)


# ---------- mesh sampling ----------
def sample_mesh(mesh, spacing):
    """Vertices plus points every `spacing` over faces larger than that (object space)."""
    n = len(mesh.vertices)
    co = np.empty(n * 3, dtype=np.float32)
    mesh.vertices.foreach_get("co", co)
    v = co.reshape(-1, 3)
    mesh.calc_loop_triangles()
    nt = len(mesh.loop_triangles)
    parts = [v]
    if nt:
        tri = np.empty(nt * 3, dtype=np.int32)
        mesh.loop_triangles.foreach_get("vertices", tri)
        tri = tri.reshape(-1, 3)
        a, b, c = v[tri[:, 0]], v[tri[:, 1]], v[tri[:, 2]]
        longest = np.maximum(np.maximum(np.linalg.norm(b - a, axis=1), np.linalg.norm(c - b, axis=1)), np.linalg.norm(a - c, axis=1))
        div = np.minimum(np.ceil(longest / spacing).astype(np.int32), 400)
        for d in np.unique(div[div > 1]):
            pick = div == d
            pa, pb, pc = a[pick], b[pick], c[pick]
            for i in range(d + 1):
                for j in range(d + 1 - i):
                    if (i, j) in ((0, 0), (d, 0), (0, d)):
                        continue                      # the corners are vertices already
                    parts.append(pa + (pb - pa) * (i / d) + (pc - pa) * (j / d))
    pts = np.concatenate(parts)
    if len(pts) > 300000:                             # dense foliage: one point per 3 cm cell is enough
        key = np.floor(pts / 0.03).astype(np.int64)
        key -= key.min(axis=0)
        span = key.max(axis=0) + 1
        flat_key = (key[:, 0] * span[1] + key[:, 1]) * span[2] + key[:, 2]
        _, keep = np.unique(flat_key, return_index=True)
        pts = pts[keep]
    return pts


def thin(pts, cell):
    """One point per cube of side `cell` (the first one found in it)."""
    key = np.floor(pts / cell).astype(np.int64)
    key -= key.min(axis=0)
    span = key.max(axis=0) + 1
    _, keep = np.unique((key[:, 0] * span[1] + key[:, 1]) * span[2] + key[:, 2], return_index=True)
    return pts[np.sort(keep)]


DIRS = np.array([[math.cos(k * math.pi / 8), math.sin(k * math.pi / 8)] for k in range(16)], dtype=np.float32)


def circle(xy):
    """A small circle round the points: centre from their extremes in 16 directions, radius to the farthest point."""
    ext = xy[np.unique((xy @ DIRS.T).argmax(axis=0))].astype(np.float64)
    c = (ext.min(axis=0) + ext.max(axis=0)) / 2
    for k in range(1, 60):                            # Badoiu-Clarkson steps towards the smallest enclosing circle
        far = ext[np.argmax(((ext - c) ** 2).sum(axis=1))]
        c = c + (far - c) / (k + 1)
    r = float(np.sqrt(((xy - c.astype(np.float32)) ** 2).sum(axis=1).max()))
    return float(c[0]), float(c[1]), r + SLACK


def clusters(xy, cell=0.5):
    """Split points into groups that are not within about a cell of each other. Returns a label per point."""
    ij = np.floor((xy - xy.min(axis=0)) / cell).astype(np.int32) + 1
    occ = np.zeros(tuple(ij.max(axis=0) + 2), dtype=bool)
    occ[ij[:, 0], ij[:, 1]] = True
    lab = np.where(occ, np.arange(1, occ.size + 1, dtype=np.int32).reshape(occ.shape), 0)
    while True:
        new = lab.copy()
        for di in (-1, 0, 1):
            for dj in (-1, 0, 1):
                if di or dj:
                    new[1:-1, 1:-1] = np.maximum(new[1:-1, 1:-1], lab[1 + di:lab.shape[0] - 1 + di, 1 + dj:lab.shape[1] - 1 + dj])
        new[~occ] = 0
        if np.array_equal(new, lab):
            break
        lab = new
    return lab[ij[:, 0], ij[:, 1]]


def join(a, b):
    """Smallest circle round two circles (x, y, r)."""
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    if d + b[2] <= a[2]:
        return a[0], a[1], a[2]
    if d + a[2] <= b[2]:
        return b[0], b[1], b[2]
    r = (d + a[2] + b[2]) / 2
    f = (r - a[2]) / d
    return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, r


def tree_entry(w, ident, source, origin_z, trunk_w=None):
    """Trunks, lowest branch, crown and enclosing cylinders for one tall instance. w: its points in world space.
    trunk_w: the trunk's own points, when w also holds parts joined to it (LAYOUT_RULES "attach"): the trunks are
    read from those alone, so low branches do not widen or shift them."""
    zmin, zmax = float(w[:, 2].min()), float(w[:, 2].max())
    foot = w[w[:, 2] < zmin + 0.5]
    fx, fy = np.median(foot[:, :2], axis=0)
    g0 = float(ground_at(fx, fy))
    if math.isnan(g0):
        # outside the ground grid: a flat scene's plane goes on; otherwise the object's own origin if that is near its
        # foot (trees made for planting have it at the ground line, with roots below), else its lowest point
        g0 = float(np.nanmedian(grid)) if flat else origin_z if zmin - 0.01 <= origin_z <= zmin + 2.0 else zmin
    h = w[:, 2] - g0
    tops = [0.5 * k for k in range(1, 13)]
    while tops[-1] < zmax - g0:
        tops.append(tops[-1] + 2.0)
    bounds = [-0.5] + tops

    tw = w if trunk_w is None else trunk_w
    th = tw[:, 2] - g0
    band = tw[(th >= 0.2) & (th < 1.2)]
    trunks = []
    if len(band):
        lab = clusters(band[:, :2], 0.25)
        for one in np.unique(lab):
            x, y, r = circle(band[lab == one, :2])
            if r < 1.0:
                trunks.append({"x": round(x, 3), "y": round(y, 3), "radius": round(r, 3)})

    def trunk_like(d):
        return any(math.hypot(d[0] - tr["x"], d[1] - tr["y"]) <= d[2] + tr["radius"] and d[2] <= tr["radius"] + 0.3 for tr in trunks)

    slices, lowest = [], None
    for lo, hi in zip(bounds, bounds[1:]):
        part = w[(h >= lo) & (h < hi)]
        discs = []
        if len(part):
            lab = clusters(part[:, :2])
            for one in np.unique(lab):
                d = circle(part[lab == one, :2])
                like = trunk_like(d)
                if not like and lowest is None and hi > 0.5:
                    lowest = max(lo, 0.0)
                discs.append([d, like and lowest is None])
        slices.append((lo, hi, discs))

    # join slices upwards into cylinders where that costs little
    shapes, open_ = [], []                            # open_: [circle, is_trunk, lo, hi]
    for lo, hi, discs in slices:
        still = []
        for d, is_trunk in discs:
            best = None
            for cyl in open_:
                if cyl[1] != is_trunk or cyl[3] != lo:
                    continue
                both = join(cyl[0], d)
                if both[2] <= min(cyl[0][2], d[2]) * 1.2 + args.merge and (best is None or both[2] < best[1][2]):
                    best = (cyl, both)
            if best:
                best[0][0], best[0][3] = best[1], hi
                open_.remove(best[0])
                still.append(best[0])
            else:
                still.append([d, is_trunk, lo, hi])
        shapes += open_
        open_ = still
    shapes += open_
    out = []
    for (x, y, r), is_trunk, lo, hi in sorted(shapes, key=lambda s: (s[2], s[0][0])):
        z0 = g0 + (lo if lo >= 0 else -1.0)           # the lowest slice reaches below the ground (slopes)
        out.append(["trunk" if is_trunk else "crown", round(x, 3), round(y, 3), round(r, 3), round(z0, 3), round(min(g0 + hi, zmax + 0.05), 3)])
    crown = None
    if lowest is not None:
        x, y, r = circle(w[h >= lowest, :2])
        crown = {"x": round(x, 3), "y": round(y, 3), "radius": round(r, 3), "bottom": round(g0 + lowest, 3), "top": round(zmax, 3)}
    return {"id": ident, "source": source, "base_z": round(g0, 3), "height": round(zmax - g0, 2), "trunks": trunks,
            "lowest_branch": None if lowest is None else round(lowest, 2), "crown": crown, "shapes": out}


def scan_boxes(w, source):
    """Boxes that enclose one object's points w (world space), by columns (LAYOUT_RULES "scan"). Each SCAN-wide column
    keeps the height span of the points in it that are at least args.low above the ground; a span that starts within
    0.5 m of the ground is taken down into it. Neighbouring columns whose spans round to the same SCAN steps are joined
    into one box, which takes the lowest and highest point of its columns. Boxes are grown by SLACK all round."""
    g = ground_at(w[:, 0], w[:, 1])
    g = np.where(np.isnan(g), float(np.nanmedian(grid)) if flat else float(w[:, 2].min()), g)
    keep = w[:, 2] - g >= args.low
    w, g = w[keep].astype(np.float64), g[keep]
    if not len(w):
        return []
    ij = np.floor((w[:, :2] - (GX0, GY0)) / SCAN).astype(np.int64)
    cols, inv = np.unique(ij, axis=0, return_inverse=True)
    inv = inv.ravel()
    lo, hi, ground = np.full(len(cols), np.inf), np.full(len(cols), -np.inf), np.full(len(cols), np.inf)
    np.minimum.at(lo, inv, w[:, 2])
    np.maximum.at(hi, inv, w[:, 2])
    np.minimum.at(ground, inv, g)
    on_ground = lo - ground < 0.5
    lo = np.where(on_ground, ground - 0.2, lo - SLACK)
    hi = hi + SLACK
    cells = {}
    for (i, j), a, b, attached in zip(cols.tolist(), lo.tolist(), hi.tolist(), on_ground.tolist()):
        cells[(i, j)] = (("ground" if attached else math.floor(a / SCAN_STEP)), math.ceil(b / SCAN_STEP), a, b)
    done, out = set(), []
    for i, j in sorted(cells):
        if (i, j) in done:
            continue
        key = cells[(i, j)][:2]

        def same(c):
            return c in cells and c not in done and cells[c][:2] == key
        j1 = j
        while same((i, j1 + 1)):
            j1 += 1
        i1 = i
        while all(same((i1 + 1, jj)) for jj in range(j, j1 + 1)):
            i1 += 1
        span = [cells[(a, b)] for a in range(i, i1 + 1) for b in range(j, j1 + 1)]
        done.update((a, b) for a in range(i, i1 + 1) for b in range(j, j1 + 1))
        out.append([round(GX0 + (i + i1 + 1) / 2 * SCAN, 3), round(GY0 + (j + j1 + 1) / 2 * SCAN, 3),
                    round(min(c[2] for c in span), 3), round(max(c[3] for c in span), 3),
                    round((i1 - i + 1) * SCAN + 2 * SLACK, 3), round((j1 - j + 1) * SCAN + 2 * SLACK, 3), 0.0, source])
    return out


def evaluated_mesh(ob):
    """The mesh a rendered object is drawn with; curves, text and the like are converted (the caller clears it)."""
    return ob.data if ob.type == "MESH" else ob.to_mesh()


# ---------- every evaluated instance ----------
t = time.time()
scale_max = Counter()
for inst in dg.object_instances:
    if inst.object.type == "MESH" or (RULES and inst.object.type in ("CURVE", "SURFACE", "META", "FONT")):
        name = inst.object.original.name
        scale_max[name] = max(scale_max[name], max(inst.matrix_world.to_scale()))
points, seen, trees, boxes, box_sources = {}, Counter(), [], [], []
left_out = Counter()
scanned = Counter()
ATTACH = RULES.get("attach", {})
attach_to, attach_parts = [], []              # (points, ident, name, origin z, origin) of trunks, (points, origin, name) of parts
skipped_heights = {}
listed_twice, instance_keys = 0, set()
for inst in dg.object_instances:
    ob = inst.object
    orig = ob.original
    if RULES:                                  # Winter Forest lists each scattered instance twice (two nesting levels)
        ikey = (orig.name, tuple(np.round(np.array(inst.matrix_world, dtype=np.float64)[:3].ravel(), 4).tolist()))
        if ikey in instance_keys:
            listed_twice += 1
            continue
        instance_keys.add(ikey)
    if ob.type != "MESH":
        if ob.type in ("CURVE", "SURFACE", "META", "FONT"):
            if not (RULES.get("scan") or orig.name in ATTACH.get("parts", ())):
                left_out["not a mesh: " + ob.type] += 1
                continue
        else:
            continue
    name = orig.name
    if orig.hide_render or volume_only(orig):
        left_out["hidden from renders or a haze volume"] += 1
        continue
    if name in RULES.get("skip", ()):
        left_out["left out by LAYOUT_RULES: " + name] += 1
        mw = np.array(inst.matrix_world, dtype=np.float64)
        gz = float(ground_at(mw[0, 3], mw[1, 3]))
        skipped_heights.setdefault(name, []).append(mw[2, 3] - gz)
        continue
    if name in ATTACH.get("to", ()) or name in ATTACH.get("parts", ()):
        if name not in points:
            mesh = evaluated_mesh(ob)
            # branch sprays have 270,000 to 510,000 vertices each: one point per 5 cm cube keeps 3,114 of them in memory
            # (5 cm cells move a point at most 0.043 m, inside the 0.1 m radius allowance with the 0.1 m face sampling)
            points[name] = thin(sample_mesh(mesh, SPACING / max(scale_max.get(name, 1.0), 1e-6)), 0.05 / max(scale_max.get(name, 1.0), 1e-6))
            if ob.type != "MESH":
                ob.to_mesh_clear()
            print(f"LAYOUT sampled {name}: {len(mesh.vertices) if ob.type == 'MESH' else 'curve'}, {len(points[name])} points kept", flush=True)
        m = np.array(inst.matrix_world, dtype=np.float64)
        w = points[name] @ m[:3, :3].T.astype(np.float32) + m[:3, 3].astype(np.float32)
        seen[name] += 1
        if name in ATTACH["to"]:
            attach_to.append((w, f"{name}#{seen[name]}" if inst.is_instance else name, name, float(m[2, 3]), m[:3, 3].copy()))
        else:
            attach_parts.append((w, m[:3, 3].copy(), name))
        continue
    if name in GROUND or (ob.type == "MESH" and not len(ob.data.vertices)):
        continue
    m = np.array(inst.matrix_world, dtype=np.float64)
    corners = np.array([list(c) for c in ob.bound_box]) @ m[:3, :3].T + m[:3, 3]
    lo, hi = corners.min(axis=0), corners.max(axis=0)
    g = float(ground_at((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2))
    rise = hi[2] - (g if not math.isnan(g) else lo[2])
    if rise < args.low:
        left_out[f"rises under {args.low} m: {name}"] += 1
        continue
    seen[name] += 1
    ident = f"{name}#{seen[name]}" if inst.is_instance else name
    if RULES.get("scan"):
        if name not in points:
            mesh = evaluated_mesh(ob)
            points[name] = sample_mesh(mesh, SPACING / max(scale_max.get(name, 1.0), 1e-6)) if len(mesh.vertices) else np.zeros((0, 3), np.float32)
            if ob.type != "MESH":
                ob.to_mesh_clear()
        if not len(points[name]):
            continue
        if name not in box_sources:
            box_sources.append(name)
        w = points[name] @ m[:3, :3].T.astype(np.float32) + m[:3, 3].astype(np.float32)
        made = scan_boxes(w, box_sources.index(name))
        boxes += made
        scanned[name] += len(made)
        continue
    if rise < args.tree_height:
        yaw = math.atan2(m[1, 0], m[0, 0])
        c, s = math.cos(yaw), math.sin(yaw)
        u, v = corners[:, 0] * c + corners[:, 1] * s, -corners[:, 0] * s + corners[:, 1] * c
        mu, mv = (u.min() + u.max()) / 2, (v.min() + v.max()) / 2
        if name not in box_sources:
            box_sources.append(name)
        boxes.append([round(mu * c - mv * s, 3), round(mu * s + mv * c, 3), round(min(lo[2], g if not math.isnan(g) else lo[2]), 3),
                      round(hi[2], 3), round(u.max() - u.min(), 3), round(v.max() - v.min(), 3), round(math.degrees(yaw), 2),
                      box_sources.index(name)])
        continue
    if name not in points:
        points[name] = sample_mesh(ob.data, SPACING / max(scale_max[name], 1e-6))
    w = points[name] @ m[:3, :3].T.astype(np.float32) + m[:3, 3].astype(np.float32)
    trees.append(tree_entry(w, ident, name, float(m[2, 3])))
if attach_to:                                  # LAYOUT_RULES "attach": parts join the nearest trunk; a tree is sliced as one
    feet = np.array([a[4][:2] for a in attach_to])
    joined = [[a[0]] for a in attach_to]
    loose = Counter()
    for w, origin, name in attach_parts:
        d = np.hypot(feet[:, 0] - origin[0], feet[:, 1] - origin[1])
        k = int(d.argmin())
        if d[k] <= ATTACH["reach"]:
            joined[k].append(w)
        else:
            loose[name] += 1
            lo, hi = w.min(axis=0), w.max(axis=0)
            g = float(ground_at((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2))
            if name not in box_sources:
                box_sources.append(name)
            boxes.append([round(float(lo[0] + hi[0]) / 2, 3), round(float(lo[1] + hi[1]) / 2, 3), round(min(float(lo[2]), g if not math.isnan(g) else float(lo[2])), 3),
                          round(float(hi[2]) + SLACK, 3), round(float(hi[0] - lo[0]) + 2 * SLACK, 3), round(float(hi[1] - lo[1]) + 2 * SLACK, 3), 0.0,
                          box_sources.index(name)])
    for (w, ident, name, oz, _), parts in zip(attach_to, joined):
        entry = tree_entry(np.concatenate(parts), ident, name, oz, trunk_w=parts[0])
        entry["parts_joined"] = len(parts) - 1
        trees.append(entry)
    print(f"LAYOUT attached: {len(attach_parts) - sum(loose.values())} of {len(attach_parts)} parts joined to {len(attach_to)} trunks; "
          f"left as boxes: {dict(loose)}", flush=True)
for name, hs in skipped_heights.items():
    hs = np.array(hs)
    print(f"LAYOUT skipped {name}: {len(hs)} instances, origin height above the ground: min {np.nanmin(hs):.2f}, median "
          f"{np.nanmedian(hs):.2f}, max {np.nanmax(hs):.2f} m", flush=True)
if listed_twice:
    print(f"LAYOUT {listed_twice} instances listed twice by Blender (same object, same place) were read once", flush=True)
print(f"LAYOUT things: {len(trees)} trees ({sum(len(tr['shapes']) for tr in trees)} cylinders, "
      f"{sum(len(tr['trunks']) for tr in trees)} trunks), {len(boxes)} boxes, {time.time() - t:.1f} s", flush=True)
for key, n in left_out.most_common(12):
    print(f"LAYOUT left out: {n} x {key}")
if scanned:
    print(f"LAYOUT scanned into columns: {len(scanned)} objects; most boxes: {scanned.most_common(12)}", flush=True)


# ---------- where a person fits (the rule in sim/shirt_render/env_test.py) ----------
def standing_ground(x, y):
    for point, normal, obj in surfaces_below(x, y, TOP):
        if obj.name in GROUND and ZLO <= point.z <= ZHI and normal.z > 0.85:
            return point.z
    return None


def standable(x, y):
    z = standing_ground(x, y)
    if z is None:
        return None
    if cast((x, y, z + CFG["gap"]), (0, 0, 1), 2.15 - CFG["gap"]):
        return None
    if CFG["open_sky"] and cast((x, y, z + 2.2), (0, 0, 1), 60):
        return None
    for k in range(8):
        a = k * math.pi / 4
        for height in (0.8, 1.5):
            if cast((x, y, z + height), (math.cos(a), math.sin(a), 0), 0.4):
                return None
    return z


t = time.time()
SX0, SY0 = CFG["x"][0] + CELL / 2, CFG["y"][0] + CELL / 2
SNX, SNY = int((CFG["x"][1] - CFG["x"][0]) / CELL), int((CFG["y"][1] - CFG["y"][0]) / CELL)
stand = np.full((SNX, SNY), np.nan)
for i in range(SNX):
    for j in range(SNY):
        z = standable(SX0 + i * CELL, SY0 + j * CELL)
        if z is not None:
            stand[i, j] = z
print(f"LAYOUT standable: {int((~np.isnan(stand)).sum())} of {SNX * SNY} cells, {time.time() - t:.1f} s", flush=True)

# ---------- launch point: standable, level, open air above, nearest the middle ----------
cyl = np.array([s[1:4] for tr in trees for s in tr["shapes"]] or [[1e9, 1e9, 0.0]])
box_xyr = np.array([[b[0], b[1], math.hypot(b[4], b[5]) / 2] for b in boxes if b[3] - b[2] > 0.5] or [[1e9, 1e9, 0.0]])
block = np.concatenate([cyl, box_xyr])
mid = ((CFG["x"][0] + CFG["x"][1]) / 2, (CFG["y"][0] + CFG["y"][1]) / 2)
launch = None
for clear in (4.0, 3.0, 2.0, 1.5, 1.0):
    best = None
    for i in range(1, SNX - 1):
        for j in range(1, SNY - 1):
            around = stand[i - 1:i + 2, j - 1:j + 2]
            if np.isnan(around).any() or around.max() - around.min() > 0.15:
                continue
            x, y = SX0 + i * CELL, SY0 + j * CELL
            if (np.hypot(block[:, 0] - x, block[:, 1] - y) - block[:, 2]).min() < clear:
                continue
            d = math.hypot(x - mid[0], y - mid[1])
            if best is None or d < best[0]:
                best = (d, x, y, float(around.max()))
    if best:
        launch = {"x": round(best[1], 3), "y": round(best[2], 3), "z": round(best[3], 3), "clear_radius": clear}
        break
if launch is None:
    raise SystemExit("no launch point: no level standable cell with 1 m of open air round it")
print(f"LAYOUT launch: {launch}", flush=True)

layout = {
    "format": 1, "scene": NAME, "made": time.strftime("%Y-%m-%d %H:%M"), "blender": bpy.app.version_string,
    "script": "sim/gazebo/scene_layout.py",
    "source": {"file": "scene.blend", "composer": CFG.get("compose"), "render_density": bool(CFG["match"]),
               "viewport_nodes_replaced": replaced},
    "settings": {"cell": CELL, "pad": args.pad, "tree_height": args.tree_height, "low": args.low, "merge": args.merge,
                 "radius_allowance": SLACK, "face_sampling": SPACING,
                 **({"rules": RULES, "scan_column": SCAN, "scan_step": SCAN_STEP, "boxes_per_object": dict(scanned)} if RULES else {})},
    "frame": {"offset": [launch["x"], launch["y"], launch["z"]],
              "note": "Gazebo's origin is the launch point with the same axes: Blender position = Gazebo position + offset"},
    "search_box": {"x": list(CFG["x"]), "y": list(CFG["y"]), "z": list(CFG["z"])},
    "launch": launch,
    "ground": {"type": "plane" if flat else "grid", "objects": sorted(GROUND), "x0": GX0, "y0": GY0, "cell": GCELL, "nx": NX, "ny": NY,
               "relief": round(relief, 3), "missing": int((~have).sum()),
               **({"z": round(float(np.nanmedian(grid)), 3)} if flat else
                  {"z": [[None if math.isnan(v) else round(float(v), 3) for v in row] for row in grid]})},
    "standable": {"rule": "sim/shirt_render/env_test.py standable()", "x0": SX0, "y0": SY0, "cell": CELL, "nx": SNX, "ny": SNY,
                  "count": int((~np.isnan(stand)).sum()),
                  "rows": ["".join("0" if math.isnan(v) else "1" for v in row) for row in stand]},
    "trees": trees,
    "box_sources": box_sources,
    **({"attached_sources": sorted(ATTACH.get("parts", []))} if ATTACH else {}),
    "boxes": boxes,
    "left_out": dict(left_out),
}


# ---------- top-down views for the eye (tools/layout_check.py draws the layout over them) ----------
def cycles_for_pictures(samples, width, height):
    """Cycles for pictures meant for the eye. On the processor with a fixed number of threads unless --gpu is given:
    the graphics cards may be busy with Gazebo, and this PC has stopped before with too much drawing at once."""
    if args.gpu:
        setup_cycles(samples, width, height)
        return
    render = scene.render
    render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples, scene.cycles.use_denoising, scene.cycles.denoising_use_gpu = samples, True, False
    render.threads_mode, render.threads = "FIXED", args.threads
    render.use_persistent_data = render.use_compositing = render.use_sequencer = render.use_border = render.use_motion_blur = False
    render.resolution_x, render.resolution_y, render.resolution_percentage = width, height, 100
    render.image_settings.media_type = "IMAGE"
    render.image_settings.file_format, render.image_settings.color_mode = "PNG", "RGB"
    render.film_transparent = False


if args.topdown:
    t = time.time()
    xs = [s[1] + k * s[3] for tr in trees for s in tr["shapes"] for k in (-1, 1)] + [GX0, GX0 + (NX - 1) * GCELL]
    ys = [s[2] + k * s[3] for tr in trees for s in tr["shapes"] for k in (-1, 1)] + [GY0, GY0 + (NY - 1) * GCELL]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    metres = max(max(xs) - min(xs), max(ys) - min(ys)) + 4
    cycles_for_pictures(args.samples, args.top_pixels, args.top_pixels)
    if CFG["daylight"]:
        daylight(150.0, 62.0)
    cam = bpy.data.objects.new("layout_cam", bpy.data.cameras.new("layout_cam"))
    cam.data.type, cam.data.ortho_scale, cam.data.clip_end = "ORTHO", metres, 2000.0
    scene.collection.objects.link(cam)
    scene.camera = cam
    top_z = max([tr["base_z"] + tr["height"] for tr in trees] + [b[3] for b in boxes] or [ZHI])
    views = [("layout_top.png", top_z + 20.0)] + ([("layout_cut.png", layout["ground"]["z"] + 1.2)] if flat else [])
    for file, z in views:
        cam.location, cam.rotation_euler = (cx, cy, z), (0, 0, 0)
        cam.data.clip_start = 0.001 if z < top_z else 0.1
        bpy.context.view_layer.update()
        render_to(OUT / file)
    layout["topdown"] = {"file": "layout_top.png", "cut_file": "layout_cut.png" if flat else None,
                         "cut_height": 1.2 if flat else None, "centre": [round(cx, 3), round(cy, 3)],
                         "metres": round(metres, 3), "pixels": args.top_pixels}
    print(f"LAYOUT top-down views: {time.time() - t:.1f} s", flush=True)

(OUT / args.out).write_text(json.dumps(layout, separators=(",", ":")), encoding="utf-8")
print(f"LAYOUT wrote {OUT / args.out} ({(OUT / args.out).stat().st_size // 1024} KB) in {time.time() - start:.1f} s", flush=True)
