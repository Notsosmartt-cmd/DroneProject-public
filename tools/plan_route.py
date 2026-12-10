"""Free-space map and route planner for the Gazebo copies of the Blender scenes (docs/SIM_PLAN.md phase 10A, step 5).

    python -I tools/plan_route.py <scene> --survey                       free share of the map at a range of heights
    python -I tools/plan_route.py <scene> --height 2.5 --goals 10 [--seed 1] [--margin 1.5]
    python -I tools/plan_route.py <scene> --height 2.5 --to X,Y          one route to a chosen point

Reads sim/environments/<scene>/layout.json (with the build choices make_world.py uses for that scene, so the map
holds exactly the shapes the world collides with) and writes sim/environments/<scene>/routes/route_<k>.json plus
free_<height>.png, a top-down picture of the map and the routes (git-ignored, like everything made from the scenes).

The map (x east, y north, Gazebo coordinates, origin at the launch point) is a 0.25 m grid at one flight height z
(metres above the launch point). A cell is blocked if the point at height z lies inside any shape grown by the margin
all round (radius and height alike: a cylinder grown by 1.5 m encloses every point within 1.5 m of the real one), or
if the ground under it is less than --ground-clear below z. The planner is A* over the free cells, with a cost that
prefers cells further from the blocked ones, then the path is straightened where a straight line keeps at least as
much room as the planned path had. Every route is out and back (it ends where it starts, at the launch point), so a
series of flights never needs PX4's straight-line flight home through the trees.

Goals (--goals N): free cells at least --min-goal metres from the launch point, picked at random (seeded) among those
whose straight line from the launch point is blocked, so the route has to find its way between the shapes.
"""
import argparse
import heapq
import json
import math
import random
import struct
import sys
import time
import zlib
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "sim" / "gazebo"))
import make_world as mw  # noqa: E402  (layout_shapes, LayoutGround, SCENE_BUILD)

CELL = 0.25


class FreeMap:
    def __init__(self, scene, height, margin=1.5, ground_clear=1.0, pad=15.0, cell=CELL, area=None):
        self.scene, self.z, self.margin, self.ground_clear, self.cell = scene, height, margin, ground_clear, cell
        layout = mw.load_layout(scene)
        build = mw.SCENE_BUILD.get(scene, {})
        self.min_box, self.crowns = build.get("min_box", 0.0), build.get("crowns", "slices")
        self.shapes = mw.layout_shapes(layout, 0.0, self.min_box, self.crowns)
        self.grown = mw.layout_shapes(layout, margin, self.min_box, self.crowns)
        self.ground = mw.LayoutGround(layout)
        ox, oy, _ = layout["frame"]["offset"]
        sb = layout["search_box"]
        if area:
            x0, x1, y0, y1 = area
        else:
            x0, x1, y0, y1 = sb["x"][0] - ox - pad, sb["x"][1] - ox + pad, sb["y"][0] - oy - pad, sb["y"][1] - oy + pad
        if not self.ground.flat:                     # stay on the ground grid
            gx1 = self.ground.x0 + (self.ground.nx - 1) * self.ground.cell
            gy1 = self.ground.y0 + (self.ground.ny - 1) * self.ground.cell
            x0, x1, y0, y1 = max(x0, self.ground.x0), min(x1, gx1), max(y0, self.ground.y0), min(y1, gy1)
        self.x0, self.y0 = x0, y0
        self.nx, self.ny = int((x1 - x0) / cell) + 1, int((y1 - y0) / cell) + 1
        self.blocked = bytearray(self.nx * self.ny)
        self._rasterise()
        self.clear = self._clearance()

    def xy(self, i, j):
        return self.x0 + i * self.cell, self.y0 + j * self.cell

    def ij(self, x, y):
        return int(round((x - self.x0) / self.cell)), int(round((y - self.y0) / self.cell))

    def inside(self, i, j):
        return 0 <= i < self.nx and 0 <= j < self.ny

    def is_blocked(self, i, j):
        return not self.inside(i, j) or self.blocked[i * self.ny + j]

    def _rasterise(self):
        for i in range(self.nx):
            for j in range(self.ny):
                x, y = self.xy(i, j)
                g = self.ground.height(x, y)
                if g is None or self.z - g < self.ground_clear:
                    self.blocked[i * self.ny + j] = 1
        for s in self.grown:
            if not s[3] <= self.z <= s[4]:
                continue
            reach = s[5] if s[0] != "box" else math.hypot(s[5], s[6]) / 2
            i0, j0 = self.ij(s[1] - reach, s[2] - reach)
            i1, j1 = self.ij(s[1] + reach, s[2] + reach)
            for i in range(max(i0, 0), min(i1, self.nx - 1) + 1):
                for j in range(max(j0, 0), min(j1, self.ny - 1) + 1):
                    if not self.blocked[i * self.ny + j]:
                        x, y = self.xy(i, j)
                        if mw.inside_shape(s, x, y, self.z):
                            self.blocked[i * self.ny + j] = 1

    def _clearance(self):
        """Distance from each cell to the nearest blocked cell (8-neighbour Dijkstra), metres; 0 on blocked cells."""
        INF = 1e9
        d = [INF] * (self.nx * self.ny)
        heap = []
        for k in range(self.nx * self.ny):
            if self.blocked[k]:
                d[k] = 0.0
                heap.append((0.0, k))
        for i in range(self.nx):                     # the map's edge counts as blocked
            for j in (0, self.ny - 1):
                k = i * self.ny + j
                if d[k] > self.cell:
                    d[k] = self.cell
                    heap.append((self.cell, k))
        for j in range(self.ny):
            for i in (0, self.nx - 1):
                k = i * self.ny + j
                if d[k] > self.cell:
                    d[k] = self.cell
                    heap.append((self.cell, k))
        heapq.heapify(heap)
        steps = [(a, b, self.cell * math.hypot(a, b)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
        while heap:
            dk, k = heapq.heappop(heap)
            if dk > d[k]:
                continue
            i, j = divmod(k, self.ny)
            for a, b, w in steps:
                ii, jj = i + a, j + b
                if 0 <= ii < self.nx and 0 <= jj < self.ny:
                    kk = ii * self.ny + jj
                    if dk + w < d[kk]:
                        d[kk] = dk + w
                        heapq.heappush(heap, (dk + w, kk))
        return d

    def clearance_at(self, x, y):
        i, j = self.ij(x, y)
        return 0.0 if self.is_blocked(i, j) else self.clear[i * self.ny + j]

    def free_share(self, region=None):
        n = free = 0
        for i in range(self.nx):
            for j in range(self.ny):
                x, y = self.xy(i, j)
                if region and not (region[0] <= x <= region[1] and region[2] <= y <= region[3]):
                    continue
                n += 1
                free += not self.blocked[i * self.ny + j]
        return free / max(n, 1)

    def segment_room(self, a, b, step=0.1):
        """Least clearance along a straight segment (0 if it touches a blocked cell)."""
        L = math.dist(a, b)
        n = max(1, int(math.ceil(L / step)))
        return min(self.clearance_at(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1))

    def plan(self, start, goal, prefer=2.5, weight=3.0):
        """A* from start to goal (x, y); None if no free path. Cost per step: length x (1 + weight x lack of room),
        lack of room = how far the cell's clearance falls short of `prefer` metres, as a share of it."""
        si, sj = self.ij(*start)
        gi, gj = self.ij(*goal)
        if self.is_blocked(si, sj) or self.is_blocked(gi, gj):
            return None
        steps = [(a, b, self.cell * math.hypot(a, b)) for a in (-1, 0, 1) for b in (-1, 0, 1) if a or b]
        start_k, goal_k = si * self.ny + sj, gi * self.ny + gj
        g = {start_k: 0.0}
        came = {}
        heap = [(0.0, start_k)]
        while heap:
            _, k = heapq.heappop(heap)
            if k == goal_k:
                break
            i, j = divmod(k, self.ny)
            for a, b, w in steps:
                ii, jj = i + a, j + b
                if self.is_blocked(ii, jj):
                    continue
                kk = ii * self.ny + jj
                lack = max(0.0, prefer - self.clear[kk]) / prefer
                cost = g[k] + w * (1 + weight * lack)
                if cost < g.get(kk, 1e18):
                    g[kk] = cost
                    came[kk] = k
                    heapq.heappush(heap, (cost + self.cell * math.hypot(ii - gi, jj - gj), kk))
        if goal_k not in g:
            return None
        cells = [goal_k]
        while cells[-1] != start_k:
            cells.append(came[cells[-1]])
        cells.reverse()
        path = [self.xy(*divmod(k, self.ny)) for k in cells]
        path[0], path[-1] = tuple(start), tuple(goal)
        return self.straighten(path)

    def straighten(self, path, want=1.0):
        """Join path points by straight lines wherever the line keeps min(want, the room the path had there)."""
        room = [self.clearance_at(*p) for p in path]
        out, i = [path[0]], 0
        while i < len(path) - 1:
            j_best = i + 1
            low = room[i + 1]
            for j in range(i + 2, len(path)):
                low = min(low, room[j])
                if self.segment_room(path[i], path[j]) >= min(want, low) - 1e-9:
                    j_best = j
            out.append(path[j_best])
            i = j_best
        return out

    def picture(self, path_png, routes=()):
        """Top-down PNG: blocked cells dark, free cells grey to white with room, routes red, launch point blue."""
        w, h = self.nx, self.ny
        px = bytearray(w * h * 3)
        for i in range(w):
            for j in range(h):
                k = i * self.ny + j
                o = ((h - 1 - j) * w + i) * 3
                if self.blocked[k]:
                    px[o:o + 3] = b"\x30\x30\x30"
                else:
                    v = int(150 + min(self.clear[k], 4.0) / 4.0 * 105)
                    px[o:o + 3] = bytes((v, v, v))
        for s in self.shapes:                         # the real shapes at this height, green
            if s[3] <= self.z <= s[4]:
                reach = s[5] if s[0] != "box" else math.hypot(s[5], s[6]) / 2
                i0, j0 = self.ij(s[1] - reach, s[2] - reach)
                i1, j1 = self.ij(s[1] + reach, s[2] + reach)
                for i in range(max(i0, 0), min(i1, w - 1) + 1):
                    for j in range(max(j0, 0), min(j1, h - 1) + 1):
                        if mw.inside_shape(s, *self.xy(i, j), self.z):
                            o = ((h - 1 - j) * w + i) * 3
                            px[o:o + 3] = b"\x20\x90\x30"

        def dot(x, y, rgb):
            i, j = self.ij(x, y)
            if self.inside(i, j):
                o = ((h - 1 - j) * w + i) * 3
                px[o:o + 3] = rgb

        for route in routes:
            for a, b in zip(route, route[1:]):
                n = max(1, int(math.dist(a, b) / (self.cell / 2)))
                for k in range(n + 1):
                    dot(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, b"\xe0\x20\x20")
        for a in range(-3, 4):
            for b in range(-3, 4):
                dot(a * self.cell, b * self.cell, b"\x20\x40\xf0")
        raw = b"".join(b"\x00" + bytes(px[r * w * 3:(r + 1) * w * 3]) for r in range(h))

        def chunk(tag, data):
            c = tag + data
            return struct.pack(">I", len(data)) + c + struct.pack(">I", zlib.crc32(c) & 0xFFFFFFFF)
        Path(path_png).write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                                   + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))


def pick_goals(fm, n, seed, min_goal, max_goal):
    rng = random.Random(seed)
    # only cells the launch point can reach through free cells
    si, sj = fm.ij(0.0, 0.0)
    reach = bytearray(fm.nx * fm.ny)
    todo = [(si, sj)]
    reach[si * fm.ny + sj] = 1
    while todo:
        i, j = todo.pop()
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ii, jj = i + a, j + b
            if not fm.is_blocked(ii, jj) and not reach[ii * fm.ny + jj]:
                reach[ii * fm.ny + jj] = 1
                todo.append((ii, jj))
    cands = []
    for i in range(fm.nx):
        for j in range(fm.ny):
            k = i * fm.ny + j
            x, y = fm.xy(i, j)
            if not reach[k] or fm.clear[k] < 1.0 or not min_goal <= math.hypot(x, y) <= max_goal:
                continue
            cands.append((x, y))
    rng.shuffle(cands)
    goals = []
    for x, y in cands:
        if len(goals) >= n:
            break
        if fm.segment_room((0.0, 0.0), (x, y)) > 0:  # a straight line would do: not a route between the shapes
            continue
        if any(math.dist((x, y), g) < 6.0 for g in goals):
            continue
        goals.append((x, y))
    return goals


def route_record(fm, scene, k, out_path, goal):
    """Out and back: the planned path to the goal and the same path reversed."""
    back = list(reversed(out_path))[1:]
    pts = out_path + back
    rooms = [fm.segment_room(a, b) for a, b in zip(out_path, out_path[1:])]
    nearest = min(nearest_shape(fm.shapes, x, y, fm.z)
                  for a, b in zip(out_path, out_path[1:])
                  for x, y in [(a[0] + (b[0] - a[0]) * t / 20, a[1] + (b[1] - a[1]) * t / 20) for t in range(21)])
    return {"made": time.strftime("%Y-%m-%d %H:%M"), "made_by": "tools/plan_route.py", "scene": scene, "world": f"scene_{scene}",
            "frame": "Gazebo world: x east, y north, metres, origin at the launch point", "route": k,
            "height_m": fm.z, "margin_m": fm.margin, "ground_clear_m": fm.ground_clear, "closed": False, "out_and_back": True,
            "goal": [round(goal[0], 2), round(goal[1], 2)],
            "length_m": round(sum(math.dist(a, b) for a, b in zip(pts, pts[1:])), 2),
            "corners": len(pts) - 2, "least_room_beyond_margin_m": round(min(rooms), 2),
            "nearest_shape_m": round(nearest, 2),
            "points": [[round(x, 3), round(y, 3)] for x, y in pts]}


def nearest_shape(shapes, x, y, z):
    """Least distance from a point to the surface of any shape (0 inside one)."""
    best = math.inf
    for s in shapes:
        dz = max(s[3] - z, z - s[4], 0.0)
        if dz >= best:
            continue
        if s[0] == "box":
            dx, dy, c, si = x - s[1], y - s[2], math.cos(s[7]), math.sin(s[7])
            u, v = abs(dx * c + dy * si) - s[5] / 2, abs(-dx * si + dy * c) - s[6] / 2
            dh = math.hypot(max(u, 0), max(v, 0))
        else:
            dh = max(math.hypot(x - s[1], y - s[2]) - s[5], 0.0)
        best = min(best, math.hypot(dh, dz))
    return best


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("scene")
    ap.add_argument("--height", type=float, default=2.5, help="flight height above the launch point, metres")
    ap.add_argument("--margin", type=float, default=1.5, help="room kept round every shape, metres (a choice)")
    ap.add_argument("--ground-clear", type=float, default=1.0, help="least height above the ground, metres")
    ap.add_argument("--pad", type=float, default=15.0, help="map reaches this far beyond the search box, metres")
    ap.add_argument("--survey", action="store_true", help="free share of the map at heights 1 to 8 m")
    ap.add_argument("--goals", type=int, default=0)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--min-goal", type=float, default=15.0)
    ap.add_argument("--max-goal", type=float, default=40.0)
    ap.add_argument("--to", help="X,Y: one route to this point")
    a = ap.parse_args()
    folder = REPO / "sim" / "environments" / a.scene / "routes"
    folder.mkdir(parents=True, exist_ok=True)
    if a.survey:
        for h in (1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 5.0, 6.0, 8.0):
            t0 = time.time()
            fm = FreeMap(a.scene, h, a.margin, a.ground_clear, a.pad)
            layout = mw.load_layout(a.scene)
            ox, oy, _ = layout["frame"]["offset"]
            sb = layout["search_box"]
            region = (sb["x"][0] - ox, sb["x"][1] - ox, sb["y"][0] - oy, sb["y"][1] - oy)
            print(f"{a.scene} at {h:.1f} m: free {fm.free_share():.1%} of the {fm.nx * fm.cell:.0f} x {fm.ny * fm.cell:.0f} m map, "
                  f"{fm.free_share(region):.1%} of the search box, launch room {fm.clearance_at(0, 0):.2f} m ({time.time() - t0:.0f} s)")
        return
    t0 = time.time()
    fm = FreeMap(a.scene, a.height, a.margin, a.ground_clear, a.pad)
    print(f"map {fm.nx} x {fm.ny} cells of {fm.cell} m at {a.height} m, margin {a.margin} m: free {fm.free_share():.1%}; "
          f"launch room beyond the margin {fm.clearance_at(0, 0):.2f} m ({time.time() - t0:.0f} s)")
    if fm.clearance_at(0, 0) <= 0:
        raise SystemExit("the launch point is not free at this height")
    goals = [tuple(float(v) for v in a.to.split(","))] if a.to else pick_goals(fm, a.goals, a.seed, a.min_goal, a.max_goal)
    routes, made = [], []
    for k, goal in enumerate(goals):
        path = fm.plan((0.0, 0.0), goal)
        if not path:
            print(f"route {k}: no free path to the goal")
            continue
        rec = route_record(fm, a.scene, k, path, goal)
        (folder / f"route_{k}.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
        routes.append(rec["points"])
        made.append(rec)
        print(f"route {k}: goal {math.hypot(*goal):.1f} m out, {rec['length_m']:.1f} m out and back, {rec['corners']} corners, "
              f"least room beyond the margin {rec['least_room_beyond_margin_m']:.2f} m, nearest shape {rec['nearest_shape_m']:.2f} m")
    png = folder / f"free_{a.height:.1f}.png"
    fm.picture(png, routes)
    (folder / "plan.json").write_text(json.dumps({"made": time.strftime("%Y-%m-%d %H:%M"), "scene": a.scene, "height_m": a.height,
                                                  "margin_m": a.margin, "ground_clear_m": a.ground_clear, "seed": a.seed,
                                                  "routes": [{k: v for k, v in r.items() if k != "points"} for r in made]}, indent=1),
                                      encoding="utf-8")
    print(f"wrote {len(made)} routes and {png.relative_to(REPO)}")


if __name__ == "__main__":
    main()
