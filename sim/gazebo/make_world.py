"""Build the project's Gazebo world and its walking-figure models.

    python -I sim/gazebo/make_world.py          (Windows or WSL; standard library only)

Inputs: the Gazebo Fuel model "actor" by Mingfei (CC BY 4.0), downloaded to
sources/downloads/gazebo_fuel/actor/model/ (not in git).
Outputs:
  sim/gazebo/models/actor_blue/   walking figure with the sweater recoloured royal blue (the target)
  sim/gazebo/models/actor_green/  the same figure unchanged, green sweater (the crosser)
  sim/gazebo/worlds/shirt_lawn.sdf
The model meshes are generated and stay out of git; the world file is kept in git.

Layout (Gazebo world frame, x forward from the take-off point, y left, metres):
  drone takes off at the origin facing +x (PX4's default spawn);
  target walks an arc of radius 9 m from -35 to +35 degrees and back, about 1 m/s;
  crosser walks the line x = 4.5 from y = -7 to +7 and back, about 1.3 m/s, between drone and target;
  a 0.8 x 1.2 x 2 m box at (6.5, 2.5) hides the target for about 1.8 s, twice per lap, seen from a 2.5 m hover at
  the origin (computed with tools/actor_truth.py). The first box (0.8 x 1.6 m at 6.5, 4.0) sat at the end of the arc
  and hid the target for 4.2 s, longer than the node's 3 s timeout; moved in phase 5.

Layout mode (docs/SIM_PLAN.md, phase 10A step 2): a world of plain shapes from the layout of a Blender scene.

    python -I sim/gazebo/make_world.py --layout grass_trees [--margin 0] [--min-box 0] [--crowns simple] [--figures]

Reads sim/environments/<scene>/layout.json (written by sim/gazebo/scene_layout.py) and writes
sim/gazebo/worlds/scene_<scene>.sdf, a record of what it holds in scene_<scene>.json, and meshes in
sim/gazebo/models/scene_<scene>/ (what is drawn, and the ground of a scene that is not flat). All of it comes from
third-party scenes and stays out of git. Gazebo's origin is the layout's launch point, with the same axes as the
Blender scene. Trunks and crowns are upright cylinders and everything else is a box, in flat colours, each enclosing
the thing it stands for. Each shape is a plain cylinder or box collision; all shapes of a kind are drawn as one
mesh. --margin makes the collision shapes larger than the drawn ones by that much all round.

Site mode (docs/SIM_PLAN.md phase 10 step 2): a world from the site file made by tools/kml_site.py.

    python -I sim/gazebo/make_world.py --site [site.json] [--name home] [--fill 4 --fill-area forest_area --seed 1]

Writes sim/gazebo/worlds/site_<name>.sdf and .json, meshes in sim/gazebo/models/site_<name>/. Origin at the launch
point, x east, y north; the world's latitude and longitude are the launch point's, so these files locate the house
and stay out of git. Both areas and the patrol route are drawn on the ground; the house block is a PLACEHOLDER
(not measured); --fill plants random trunks that far apart in an area until the survey's tree list exists.
"""
import argparse
import json
import math
import shutil
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = REPO / "sources" / "downloads" / "gazebo_fuel" / "actor" / "model"
MODELS = REPO / "sim" / "gazebo" / "models"
WORLD = REPO / "sim" / "gazebo" / "worlds" / "shirt_lawn.sdf"

# walk.dae colours are linear RGB. Royal blue is sRGB (65, 105, 225), hue about 225 degrees.
SWEATER_GREEN = "0.09837106 0.254824 0.07500499 1"


def srgb_to_linear(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


ROYAL_BLUE = " ".join(f"{srgb_to_linear(v):.6f}" for v in (65, 105, 225)) + " 1"

MODEL_CONFIG = """<?xml version="1.0"?>
<model>
  <name>{name}</name>
  <version>1.0</version>
  <sdf version="1.9">model.sdf</sdf>
  <author><name>Mingfei (Gazebo Fuel model "actor", CC BY 4.0); {note}</name></author>
  <description>Walking figure for the shirt-tracking simulation. Source: https://fuel.gazebosim.org/1.0/Mingfei/models/actor</description>
</model>
"""


def make_models():
    walk = (SRC / "meshes" / "walk.dae").read_text(encoding="utf-8")
    if walk.count(SWEATER_GREEN) != 2:  # ambient and diffuse of the sweater material
        raise SystemExit(f"expected the sweater colour twice in walk.dae, found {walk.count(SWEATER_GREEN)}")
    for name, text, note in (("actor_blue", walk.replace(SWEATER_GREEN, ROYAL_BLUE), "sweater recoloured royal blue"),
                             ("actor_green", walk, "unchanged")):
        d = MODELS / name
        (d / "meshes").mkdir(parents=True, exist_ok=True)
        (d / "meshes" / "walk.dae").write_text(text, encoding="utf-8", newline="\n")
        (d / "model.config").write_text(MODEL_CONFIG.format(name=name, note=note), encoding="utf-8")
        shutil.copyfile(SRC / "model.sdf", d / "model.sdf")


def waypoint(t, x, y, yaw):
    return f"          <waypoint><time>{t:.2f}</time><pose>{x:.3f} {y:.3f} 1.0 0 0 {yaw:.4f}</pose></waypoint>"


def densify(points, step=0.25):
    """Add points every `step` metres. Gazebo smooths an actor's motion between waypoints (it eases in and out
    of long legs), so dense waypoints keep it on the straight-line timing that tools/actor_truth.py assumes."""
    out = [points[0]]
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        n = max(1, math.ceil(math.hypot(x1 - x0, y1 - y0) / step))
        out += [(x0 + (x1 - x0) * k / n, y0 + (y1 - y0) * k / n) for k in range(1, n + 1)]
    return out


# S4 (2026-12-10, --turn-rate): the figures turn on the spot at no more than this many degrees a second (None: a
# fixed turn_s for any angle, 180 degrees a second for a turnaround, as the worlds were built until then)
TURN_RATE_DEG_S = None


def turn_time(turn_s, d_yaw):
    """Seconds for a turn on the spot of d_yaw radians."""
    if TURN_RATE_DEG_S:
        return max(turn_s, abs(math.degrees(math.remainder(d_yaw, 2 * math.pi))) / TURN_RATE_DEG_S)
    return turn_s


def path_waypoints(points, speed, turn_s=1.0):
    """points: list of (x, y). Walk them in order, turn on the spot, walk back, and end facing the start."""
    out, t = [], 0.0
    points = densify(points)
    legs = points + points[-2::-1]
    for i, (x, y) in enumerate(legs):
        if i + 1 < len(legs):
            nx, ny = legs[i + 1]
            yaw = math.atan2(ny - y, nx - x)
        if i > 0:
            px, py = legs[i - 1]
            t += math.hypot(x - px, y - py) / speed
            prev_yaw = math.atan2(y - py, x - px)
            out.append(waypoint(t, x, y, prev_yaw))
            if abs(math.remainder(yaw - prev_yaw, 2 * math.pi)) > 0.5:  # turnaround
                t += turn_time(turn_s, yaw - prev_yaw)
                out.append(waypoint(t, x, y, yaw))
        else:
            out.append(waypoint(t, x, y, yaw))
    first_yaw = math.atan2(legs[1][1] - legs[0][1], legs[1][0] - legs[0][0])
    if abs(math.remainder(first_yaw - prev_yaw, 2 * math.pi)) > 0.5:  # turn back to the start heading before the loop repeats
        t += turn_time(turn_s, first_yaw - prev_yaw)
        out.append(waypoint(t, legs[-1][0], legs[-1][1], first_yaw))
    return out, t


def timeline_waypoints(steps, turn_s=1.0):
    """steps: ("walk", [(x, y), ...], speed) or ("stand", yaw, seconds) or ("face", yaw). Walks face their direction
    of travel; a heading change of more than 0.5 rad turns on the spot for turn_s first. Used by the phase 6 world,
    where the target stops, faces the drone, then turns its back (SIM_PLAN phase 6)."""
    out, t, x, y, yaw = [], 0.0, None, None, None

    def turn_to(new_yaw):
        nonlocal t, yaw
        if yaw is not None and abs(math.remainder(new_yaw - yaw, 2 * math.pi)) > 0.5:
            t += turn_time(turn_s, new_yaw - yaw)
            out.append(waypoint(t, x, y, new_yaw))
        yaw = new_yaw

    for step in steps:
        if step[0] == "start":  # ("start", x, y, yaw): begin standing here rather than at the first walk's start
            x, y, yaw = step[1], step[2], step[3]
            out.append(waypoint(t, x, y, yaw))
        elif step[0] == "walk":
            pts = densify(step[1])
            if x is None:
                x, y = pts[0]
                yaw = math.atan2(pts[1][1] - y, pts[1][0] - x)
                out.append(waypoint(t, x, y, yaw))
            for nx, ny in pts[1:]:
                heading = math.atan2(ny - y, nx - x)
                turn_to(heading)
                t += math.hypot(nx - x, ny - y) / step[2]
                x, y = nx, ny
                out.append(waypoint(t, x, y, yaw))
        elif step[0] == "stand":
            turn_to(step[1])
            t += step[2]
            out.append(waypoint(t, x, y, yaw))
        elif step[0] == "face":
            turn_to(step[1])
    return out, t


def actor_xml(name, model, wps, period, delay=0.0):
    uri = f"model://{model}/meshes/walk.dae"
    return f"""    <!-- {name}: loop of {period:.1f} s -->
    <actor name="{name}">
      <skin><filename>{uri}</filename><scale>1.0</scale></skin>
      <animation name="walking"><filename>{uri}</filename><interpolate_x>true</interpolate_x></animation>
      <script>
        <loop>true</loop>
        <delay_start>{delay:.1f}</delay_start>
        <auto_start>true</auto_start>
        <trajectory id="0" type="walking">
{chr(10).join(wps)}
        </trajectory>
      </script>
    </actor>"""


def actor(name, model, points, speed, delay=0.0):
    wps, period = path_waypoints(points, speed)
    uri = f"model://{model}/meshes/walk.dae"
    return f"""    <!-- {name}: loop of {period:.1f} s -->
    <actor name="{name}">
      <skin><filename>{uri}</filename><scale>1.0</scale></skin>
      <animation name="walking"><filename>{uri}</filename><interpolate_x>true</interpolate_x></animation>
      <script>
        <loop>true</loop>
        <delay_start>{delay:.1f}</delay_start>
        <auto_start>true</auto_start>
        <trajectory id="0" type="walking">
{chr(10).join(wps)}
        </trajectory>
      </script>
    </actor>"""


def box(name, x, y, sx, sy, sz, rgb):
    geom = f"<geometry><box><size>{sx} {sy} {sz}</size></box></geometry>"
    return f"""    <model name="{name}">
      <static>true</static>
      <pose>{x} {y} {sz / 2} 0 0 0</pose>
      <link name="link">
        <collision name="collision">{geom}</collision>
        <visual name="visual">{geom}<material><diffuse>{rgb} 1</diffuse><ambient>{rgb} 1</ambient></material></visual>
      </link>
    </model>"""


WORLD_TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<!-- Generated by sim/gazebo/make_world.py; edit that script, not this file.
     Based on PX4 v1.18.0 Tools/simulation/gz/worlds/lawn.sdf (physics, lights, ground, Zurich coordinates).
     Walking figures: Gazebo Fuel model "actor" by Mingfei, CC BY 4.0. -->
<sdf version="1.9">
  <world name="{world_name}">
    <physics type="ode">
      <max_step_size>0.004</max_step_size>
      <real_time_factor>1.0</real_time_factor>
      <real_time_update_rate>250</real_time_update_rate>
    </physics>
    <gravity>0 0 -9.8</gravity>
    <magnetic_field>6e-06 2.3e-05 -4.2e-05</magnetic_field>
    <atmosphere type="adiabatic"/>
    <scene>
      <sky><clouds><speed>12</speed></clouds></sky>
      <grid>false</grid>
      <ambient>0.5 0.5 0.5 0.3</ambient>
      <background>0.3 0.3 0.3 0.3</background>
      <shadows>true</shadows>
    </scene>
    <model name="ground_plane">
      <static>true</static>
      <link name="link">
        <collision name="collision">
          <geometry><plane><normal>0 0 1</normal><size>1 1</size></plane></geometry>
          <surface>
            <friction><ode><mu>0.6</mu><mu2>0.6</mu2></ode></friction>
            <bounce/>
            <contact><collide_bitmask>65535</collide_bitmask><ode><min_depth>0.005</min_depth><kp>1e8</kp></ode></contact>
          </surface>
        </collision>
        <visual name="visual">
          <cast_shadows>false</cast_shadows>
          <geometry><plane><normal>0 0 1</normal><size>400 400</size></plane></geometry>
          <material><diffuse>0.6 1.0 0.25 0.5</diffuse><specular>0 0 0 0</specular><emissive>0 0 0 0</emissive></material>
        </visual>
      </link>
    </model>
    <light name="sunUTC" type="directional">
      <pose>0 0 500 0 -0 0</pose>
      <cast_shadows>true</cast_shadows>
      <intensity>1</intensity>
      <direction>0.001 0.625 -0.78</direction>
      <diffuse>0.904 0.904 0.904 1</diffuse>
      <specular>0.271 0.271 0.271 1</specular>
      <attenuation><range>2000</range><linear>0</linear><constant>1</constant><quadratic>0</quadratic></attenuation>
    </light>
    <light type="directional" name="sun_2">
      <cast_shadows>true</cast_shadows>
      <pose>200 200 200 0 0 0</pose>
      <diffuse>0.5 0.5 0.5 0.3</diffuse>
      <specular>0.2 0.2 0.2 0.3</specular>
      <attenuation><range>2000</range><constant>1</constant><linear>0</linear><quadratic>0</quadratic></attenuation>
      <direction>0.01 0.01 -0.9</direction>
    </light>
    <spherical_coordinates>
      <surface_model>EARTH_WGS84</surface_model>
      <world_frame_orientation>ENU</world_frame_orientation>
      <latitude_deg>47.397971057728974</latitude_deg>
      <longitude_deg>8.546163739800146</longitude_deg>
      <elevation>0</elevation>
    </spherical_coordinates>

{objects}

{actors}
  </world>
</sdf>
"""


# ---------- layout mode: a world of plain shapes from the layout of a Blender scene (SIM_PLAN phase 10A, step 2) ----------
ENVIRONMENTS = REPO / "sim" / "environments"
SHAPE_COLOUR = {"trunk": "0.33 0.23 0.15", "crown": "0.12 0.33 0.14", "box": "0.42 0.47 0.22", "ground": "0.36 0.42 0.2",
                "beyond": "0.3 0.3 0.26"}
# Build choices that were measured for a scene, used unless the command line says otherwise, so that one command
# rebuilds each copy as it was tested (docs/SIM_SETUP.md, phase 10A).
SCENE_BUILD = {
    # Pine Ridge: its 999 grass clumps, none 1 m high, are left out. With them the world has 2,297 collision shapes
    # and ran at 0.93 to 0.96 of real time with physics alone; without them 1,298 and 1.00 (2026-12-08).
    "pine_ridge": {"min_box": 1.0},
    # Winter Forest at render density (2026-12-09): 3,499 trees (13,581 cylinders) over 105 x 86 m and 21,651 boxes,
    # 20,019 of them snow lumps under 1 m. Boxes under 1 m are merged into 1 m cells (merge_low), and only shapes within
    # 10 m of the search box collide (collide_within); the rest are drawn only.
    "winter_forest": {"merge_low": 1.0, "collide_within": 10.0},
    # City (2026-12-09): only shapes within 10 m of the search box collide (the copy's buildings reach 30 m past it)
    "city_day": {"collide_within": 10.0},
}


def _merge_low(shapes, height, cell=1.0, step=0.5, longest=4):
    """Boxes lower than `height` joined into boxes over a grid of `cell`-wide squares: each square takes the lowest bottom
    and highest top of the boxes that reach into it, and neighbouring squares whose heights round to the same `step`
    are joined (at most `longest` squares each way, so a slope does not lift a long box much). Encloses every box."""
    low = [s for s in shapes if s[0] == "box" and s[4] - s[3] < height]
    out = [s for s in shapes if not (s[0] == "box" and s[4] - s[3] < height)]
    cells = {}
    for _, x, y, z0, z1, sx, sy, yaw in low:
        c, s = abs(math.cos(yaw)), abs(math.sin(yaw))
        hx, hy = (sx * c + sy * s) / 2, (sx * s + sy * c) / 2
        for i in range(math.floor((x - hx) / cell), math.floor((x + hx) / cell) + 1):
            for j in range(math.floor((y - hy) / cell), math.floor((y + hy) / cell) + 1):
                lo, hi = cells.get((i, j), (math.inf, -math.inf))
                cells[(i, j)] = (min(lo, z0), max(hi, z1))
    done = set()
    for i, j in sorted(cells):
        if (i, j) in done:
            continue
        key = math.ceil((cells[(i, j)][1] - cells[(i, j)][0]) / step)

        def same(c):
            return c in cells and c not in done and math.ceil((cells[c][1] - cells[c][0]) / step) == key
        j1 = j
        while j1 - j + 1 < longest and same((i, j1 + 1)):
            j1 += 1
        i1 = i
        while i1 - i + 1 < longest and all(same((i1 + 1, jj)) for jj in range(j, j1 + 1)):
            i1 += 1
        span = [cells[(a, b)] for a in range(i, i1 + 1) for b in range(j, j1 + 1)]
        done.update((a, b) for a in range(i, i1 + 1) for b in range(j, j1 + 1))
        out.append(("box", (i + i1 + 1) / 2 * cell, (j + j1 + 1) / 2 * cell, min(z[0] for z in span), max(z[1] for z in span),
                    (i1 - i + 1) * cell, (j1 - j + 1) * cell, 0.0))
    return out


def scene_shapes(layout, scene, margin=0.0, min_box=0.0, crowns="slices"):
    """(drawn, solid) shapes of a copy with the scene's SCENE_BUILD choices that reshape it: merge_low (boxes under that
    height merged into grid boxes) and collide_within (only shapes whose centre is within that many metres of the
    search box collide; all are drawn). Without those choices this is layout_shapes() twice."""
    build = SCENE_BUILD.get(scene, {})
    drawn, solid = layout_shapes(layout, 0.0, min_box, crowns), layout_shapes(layout, margin, min_box, crowns)
    if build.get("merge_low"):
        drawn, solid = _merge_low(drawn, build["merge_low"]), _merge_low(solid, build["merge_low"])
    if build.get("collide_within") is not None:
        ox, oy, _ = layout["frame"]["offset"]
        sb, pad = layout["search_box"], build["collide_within"]
        solid = [s for s in solid if sb["x"][0] - pad <= s[1] + ox <= sb["x"][1] + pad and sb["y"][0] - pad <= s[2] + oy <= sb["y"][1] + pad]
    return drawn, solid
# the views world (tools/layout_check.py) is unlit, one pure colour per kind, so a camera frame can be read by colour
FLAT_COLOUR = {"trunk": "1 0 0", "crown": "0 0 1", "box": "1 0 1", "ground": "0 1 0"}


def load_layout(scene):
    path = ENVIRONMENTS / scene / "layout.json"
    if not path.exists():
        raise SystemExit(f"no {path}: run sim/gazebo/scene_layout.py on that scene first (see its first lines)")
    return json.loads(path.read_text(encoding="utf-8"))


def _join(a, b):
    """Smallest circle (x, y, r) round two circles."""
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    if d + b[2] <= a[2]:
        return a
    if d + a[2] <= b[2]:
        return b
    r = (d + a[2] + b[2]) / 2
    f = (r - a[2]) / d
    return a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, r


def layout_shapes(layout, margin=0.0, min_box=0.0, crowns="slices"):
    """The layout's solid things as plain shapes in Gazebo coordinates (origin at the launch point), each grown by
    `margin` all round. Cylinders are (kind, x, y, z0, z1, radius) with kind "trunk" or "crown"; boxes are
    ("box", x, y, z0, z1, size_x, size_y, yaw in radians). min_box leaves out boxes that rise less than that.
    crowns="simple" swaps a tree's slices for one cylinder per trunk and one for the crown (fewer, larger shapes)."""
    ox, oy, oz = layout["frame"]["offset"]
    out = []
    for tree in layout["trees"]:
        parts = tree["shapes"]
        if crowns == "simple" and tree["crown"] and tree["trunks"]:
            crown = tree["crown"]
            stems = {}
            for kind, x, y, r, z0, z1 in parts:
                if z0 >= crown["bottom"]:
                    continue
                near = min(range(len(tree["trunks"])), key=lambda k: math.hypot(tree["trunks"][k]["x"] - x, tree["trunks"][k]["y"] - y))
                stems[near] = (_join(stems[near][0], (x, y, r)), min(stems[near][1], z0)) if near in stems else ((x, y, r), z0)
            parts = [["trunk", c[0], c[1], c[2], z0, crown["bottom"]] for c, z0 in stems.values()]
            parts.append(["crown", crown["x"], crown["y"], crown["radius"], crown["bottom"], crown["top"]])
        for kind, x, y, r, z0, z1 in parts:
            if kind == "crown" and z1 <= tree["base_z"] + 0.51 and any(math.hypot(t["x"] - x, t["y"] - y) <= r for t in tree["trunks"]):
                kind = "trunk"                        # a root flare, wider than the trunk above it: brown, not green
            out.append((kind, x - ox, y - oy, z0 - oz - margin, z1 - oz + margin, r + margin))
    for x, y, z0, z1, sx, sy, yaw, _ in layout["boxes"]:
        if z1 - z0 >= min_box:
            out.append(("box", x - ox, y - oy, z0 - oz - margin, z1 - oz + margin, sx + 2 * margin, sy + 2 * margin, math.radians(yaw)))
    return out


def inside_shape(shape, x, y, z):
    """Whether a point (Gazebo coordinates) is inside one shape from layout_shapes()."""
    if not shape[3] <= z <= shape[4]:
        return False
    if shape[0] == "box":
        dx, dy, c, s = x - shape[1], y - shape[2], math.cos(shape[7]), math.sin(shape[7])
        return abs(dx * c + dy * s) <= shape[5] / 2 and abs(-dx * s + dy * c) <= shape[6] / 2
    return math.hypot(x - shape[1], y - shape[2]) <= shape[5]


class LayoutGround:
    """The layout's ground in Gazebo coordinates: a plane, or the height grid as the triangles the mesh is made of.
    Grid points where the Blender scene has no ground take the height of the nearest point that has."""

    def __init__(self, layout):
        g = layout["ground"]
        self.ox, self.oy, self.oz = layout["frame"]["offset"]
        self.flat = g["type"] == "plane"
        self.x0, self.y0, self.cell, self.nx, self.ny = g["x0"] - self.ox, g["y0"] - self.oy, g["cell"], g["nx"], g["ny"]
        if self.flat:
            self.z = g["z"] - self.oz
            return
        self.real = [[v is not None for v in row] for row in g["z"]]
        self.grid = [[None if v is None else v - self.oz for v in row] for row in g["z"]]
        edge = [(i, j) for i in range(self.nx) for j in range(self.ny) if self.real[i][j]]
        while edge:                                   # spread outwards from the real ground, one ring at a time
            nxt = []
            for i, j in edge:
                for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
                    if 0 <= a < self.nx and 0 <= b < self.ny and self.grid[a][b] is None:
                        self.grid[a][b] = self.grid[i][j]
                        nxt.append((a, b))
            edge = nxt

    def height(self, x, y, real_only=False):
        """Ground height under a Gazebo (x, y); None outside the grid (or, with real_only, off the scene's own ground)."""
        if self.flat:
            return self.z
        fx, fy = (x - self.x0) / self.cell, (y - self.y0) / self.cell
        if not (0 <= fx <= self.nx - 1 and 0 <= fy <= self.ny - 1):
            return None
        i, j = min(int(fx), self.nx - 2), min(int(fy), self.ny - 2)
        if real_only and not (self.real[i][j] and self.real[i + 1][j] and self.real[i + 1][j + 1] and self.real[i][j + 1]):
            return None
        u, v = fx - i, fy - j
        za, zb, zc, zd = self.grid[i][j], self.grid[i + 1][j], self.grid[i + 1][j + 1], self.grid[i][j + 1]
        return za + u * (zb - za) + v * (zc - zb) if u >= v else za + u * (zc - zd) + v * (zd - za)

    def write_mesh(self, folder):
        """ground.obj with two materials: the scene's own ground, and the made-up ground beyond its edge."""
        rows = ["# Generated by sim/gazebo/make_world.py from a layout.json; not in git", "mtllib ground.mtl"]
        for i in range(self.nx):
            for j in range(self.ny):
                rows.append(f"v {self.x0 + i * self.cell:.3f} {self.y0 + j * self.cell:.3f} {self.grid[i][j]:.3f}")
        for i in range(self.nx):
            for j in range(self.ny):
                a, b = self.grid[max(i - 1, 0)][j], self.grid[min(i + 1, self.nx - 1)][j]
                c, d = self.grid[i][max(j - 1, 0)], self.grid[i][min(j + 1, self.ny - 1)]
                sx = (a - b) / ((min(i + 1, self.nx - 1) - max(i - 1, 0)) * self.cell)
                sy = (c - d) / ((min(j + 1, self.ny - 1) - max(j - 1, 0)) * self.cell)
                n = math.sqrt(sx * sx + sy * sy + 1)
                rows.append(f"vn {sx / n:.4f} {sy / n:.4f} {1 / n:.4f}")
        faces = {"ground": [], "beyond": []}
        for i in range(self.nx - 1):
            for j in range(self.ny - 1):
                a, b, c, d = (i * self.ny + j + 1, (i + 1) * self.ny + j + 1, (i + 1) * self.ny + j + 2, i * self.ny + j + 2)
                real = self.real[i][j] and self.real[i + 1][j] and self.real[i + 1][j + 1] and self.real[i][j + 1]
                faces["ground" if real else "beyond"] += [f"f {a}//{a} {b}//{b} {c}//{c}", f"f {a}//{a} {c}//{c} {d}//{d}"]
        for name, lines in faces.items():
            if lines:
                rows += [f"usemtl {name}"] + lines
        (folder / "meshes" / "ground.obj").write_text("\n".join(rows) + "\n", encoding="utf-8", newline="\n")
        (folder / "meshes" / "ground.mtl").write_text("".join(
            f"newmtl {name}\nKa {SHAPE_COLOUR[name]}\nKd {SHAPE_COLOUR[name]}\nKs 0 0 0\nd 1\n\n" for name in faces), encoding="utf-8", newline="\n")
        return len(faces["ground"]) + len(faces["beyond"])


def _material(kind, flat):
    if flat:
        return (f"<material><diffuse>0 0 0 1</diffuse><ambient>0 0 0 1</ambient><specular>0 0 0 1</specular>"
                f"<emissive>{FLAT_COLOUR[kind]} 1</emissive></material>")
    return f"<material><diffuse>{SHAPE_COLOUR[kind]} 1</diffuse><ambient>{SHAPE_COLOUR[kind]} 1</ambient><specular>0 0 0 1</specular></material>"


def _shape_xml(shape):
    """(pose, geometry) of one shape from layout_shapes()."""
    pose = f"<pose>{shape[1]:.3f} {shape[2]:.3f} {(shape[3] + shape[4]) / 2:.3f} 0 0 {shape[7] if shape[0] == 'box' else 0:.4f}</pose>"
    if shape[0] == "box":
        return pose, f"<geometry><box><size>{shape[5]:.3f} {shape[6]:.3f} {shape[4] - shape[3]:.3f}</size></box></geometry>"
    return pose, f"<geometry><cylinder><radius>{shape[5]:.3f}</radius><length>{shape[4] - shape[3]:.3f}</length></cylinder></geometry>"


def _model_folder(scene, prefix="scene"):
    """sim/gazebo/models/scene_<scene>/ (not in git), where a copy's generated meshes go (site_<name>/ for a site world)."""
    folder = MODELS / f"{prefix}_{scene}"
    (folder / "meshes").mkdir(parents=True, exist_ok=True)
    (folder / "model.config").write_text(
        f'<?xml version="1.0"?>\n<model>\n  <name>{folder.name}</name>\n  <version>1.0</version>\n'
        "  <description>Meshes generated by sim/gazebo/make_world.py from a layout.json</description>\n</model>\n", encoding="utf-8")
    return folder


def _write_shapes_mesh(path, shapes, sides=16):
    """One OBJ file holding all the given shapes, so thousands of them are drawn as one visual. Each shape is one
    more entity for Gazebo to keep track of at every step; 2,297 separate visuals and as many collisions ran a
    physics-only Pine Ridge at 0.93 of real time (2026-12-08). Cylinders get `sides` flat sides, which touch the true
    circle at their corners, so what is drawn is never larger than the collision shape."""
    ring = [(math.cos(2 * math.pi * k / sides), math.sin(2 * math.pi * k / sides)) for k in range(sides)]
    v = []
    vn = [f"vn {c:.4f} {s:.4f} 0" for c, s in ring] + ["vn 0 0 1", "vn 0 0 -1"]
    up, down = sides + 1, sides + 2
    f = []
    for shape in shapes:
        base = len(v) + 1
        if shape[0] == "box":
            _, x, y, z0, z1, sx, sy, yaw = shape
            c, s = math.cos(yaw), math.sin(yaw)
            for z in (z0, z1):
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    v.append(f"v {x + a * sx / 2 * c - b * sy / 2 * s:.3f} {y + a * sx / 2 * s + b * sy / 2 * c:.3f} {z:.3f}")
            side = len(vn) + 1
            vn += [f"vn {c:.4f} {s:.4f} 0", f"vn {-s:.4f} {c:.4f} 0", f"vn {-c:.4f} {-s:.4f} 0", f"vn {s:.4f} {-c:.4f} 0"]
            for k, n in ((1, side), (2, side + 1), (3, side + 2), (0, side + 3)):      # the side that starts at corner k
                a, b = base + k, base + (k + 1) % 4
                f += [f"f {a}//{n} {b}//{n} {b + 4}//{n}", f"f {a}//{n} {b + 4}//{n} {a + 4}//{n}"]
            f += [f"f {base + 4}//{up} {base + 5}//{up} {base + 6}//{up}", f"f {base + 4}//{up} {base + 6}//{up} {base + 7}//{up}",
                  f"f {base}//{down} {base + 2}//{down} {base + 1}//{down}", f"f {base}//{down} {base + 3}//{down} {base + 2}//{down}"]
            continue
        _, x, y, z0, z1, r = shape
        for z in (z0, z1):
            v += [f"v {x + r * c:.3f} {y + r * s:.3f} {z:.3f}" for c, s in ring]
        v += [f"v {x:.3f} {y:.3f} {z0:.3f}", f"v {x:.3f} {y:.3f} {z1:.3f}"]
        low, high = base + 2 * sides, base + 2 * sides + 1
        for k in range(sides):
            n = (k + 1) % sides
            a, b, c, d = base + k, base + n, base + sides + n, base + sides + k
            f += [f"f {a}//{k + 1} {b}//{n + 1} {c}//{n + 1}", f"f {a}//{k + 1} {c}//{n + 1} {d}//{k + 1}",
                  f"f {high}//{up} {d}//{up} {c}//{up}", f"f {low}//{down} {b}//{down} {a}//{down}"]
    path.write_text("\n".join(["# Generated by sim/gazebo/make_world.py from a layout.json; not in git"] + v + vn + f) + "\n",
                    encoding="utf-8", newline="\n")
    return len(f)


def _things_xml(scene, drawn, solid, flat, prefix="scene"):
    """One static model for every shape: one mesh visual per kind (trunks, crowns, boxes), and a plain cylinder or box
    collision per shape (the same shapes, grown by the margin if any). The views world has no collisions."""
    rows = ['    <model name="scene_things">', "      <static>true</static>", '      <link name="link">']
    folder = _model_folder(scene, prefix)
    for kind in ("trunk", "crown", "box"):
        some = [d for d in drawn if d[0] == kind]
        if some:
            triangles = _write_shapes_mesh(folder / "meshes" / f"things_{kind}.obj", some)
            rows.append(f'        <!-- {len(some)} {kind} shapes drawn as one mesh of {triangles} triangles -->')
            rows.append(f'        <visual name="{kind}"><geometry><mesh><uri>model://{folder.name}/meshes/things_{kind}.obj</uri></mesh></geometry>'
                        f"{_material(kind, flat)}</visual>")
    if not flat:
        for k, s in enumerate(solid):
            pose, geometry = _shape_xml(s)
            rows.append(f'        <collision name="c{k}">{pose}{geometry}</collision>')
    return "\n".join(rows + ["      </link>", "    </model>"])


def _ground_xml(scene, ground, flat):
    if ground.flat:
        if not flat and ground.z == 0:
            return GROUND_PLANE_XML
        return f"""    <model name="ground_plane">
      <static>true</static>
      <pose>0 0 {ground.z:.3f} 0 0 0</pose>
      <link name="link">
        <collision name="collision"><geometry><plane><normal>0 0 1</normal><size>1 1</size></plane></geometry></collision>
        <visual name="visual"><cast_shadows>false</cast_shadows><geometry><plane><normal>0 0 1</normal><size>2000 2000</size></plane></geometry>{_material("ground", flat)}</visual>
      </link>
    </model>"""
    faces = ground.write_mesh(_model_folder(scene))
    mesh = f"<geometry><mesh><uri>model://scene_{scene}/meshes/ground.obj</uri></mesh></geometry>"
    return f"""    <!-- ground mesh from the layout's height grid: {faces} triangles, {ground.cell} m apart -->
    <model name="scene_ground">
      <static>true</static>
      <link name="link">
        <collision name="collision">{mesh}
          <surface><friction><ode><mu>0.6</mu><mu2>0.6</mu2></ode></friction></surface>
        </collision>
        <visual name="visual"><cast_shadows>false</cast_shadows>{mesh}{_material("ground", True) if flat else ""}</visual>
      </link>
    </model>"""


_PLANE_FROM = '    <model name="ground_plane">'
GROUND_PLANE_XML = WORLD_TEMPLATE[WORLD_TEMPLATE.index(_PLANE_FROM):WORLD_TEMPLATE.index("    </model>", WORLD_TEMPLATE.index(_PLANE_FROM)) + len("    </model>")]

VIEWS_TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<!-- Generated by sim/gazebo/make_world.py --layout {scene} --views; for tools/layout_check.py only.
     The layout's shapes at their measured size, unlit, one pure colour per kind, seen by fixed cameras. -->
<sdf version="1.9">
  <world name="{world_name}">
    <physics type="ode"><max_step_size>0.004</max_step_size><real_time_factor>1.0</real_time_factor><real_time_update_rate>250</real_time_update_rate></physics>
    <plugin filename="gz-sim-physics-system" name="gz::sim::systems::Physics"/>
    <plugin filename="gz-sim-scene-broadcaster-system" name="gz::sim::systems::SceneBroadcaster"/>
    <plugin filename="gz-sim-sensors-system" name="gz::sim::systems::Sensors"><render_engine>ogre2</render_engine></plugin>
    <scene><grid>false</grid><ambient>0 0 0 1</ambient><background>0 0 0 1</background><shadows>false</shadows></scene>
{ground}
{objects}
{cameras}
  </world>
</sdf>
"""


def _camera_xml(k, pose, width, height):
    """A fixed camera with the drone camera's lens (PX4's mono_cam: 1.74 rad across) at x, y, z, yaw in Gazebo coordinates."""
    return f"""    <model name="view_cam_{k}">
      <static>true</static>
      <pose>{pose[0]:.3f} {pose[1]:.3f} {pose[2]:.3f} 0 0 {pose[3]:.4f}</pose>
      <link name="link">
        <sensor name="camera" type="camera">
          <topic>views/cam{k}</topic>
          <camera><horizontal_fov>1.74</horizontal_fov><image><width>{width}</width><height>{height}</height></image><clip><near>0.1</near><far>3000</far></clip></camera>
          <always_on>1</always_on><update_rate>2</update_rate>
        </sensor>
      </link>
    </model>"""


# --look light (phase 10A step 6, 2026-12-09): brighter trunks and crowns, and crown shapes that cast no shadows, for the
# drone camera only; collisions, shapes and meshes are the same. In the plain Pine Ridge copy the stock detector found
# the dark blue target against the dark trunks and shaded crowns in 22-40% of frames (98.5% in Grass and trees).
LIGHT_COLOUR = {"trunk": "0.62 0.50 0.38", "crown": "0.42 0.66 0.40"}


# --look textured (phase 10 step 3, 2026-12-09): the trees drawn with the textured models from sim/gazebo/export_trees.py,
# scaled to each layout tree's height and stood on its first trunk, and a textured ground; drawing only, the collision
# shapes are the plain ones. trees: (pattern in the tree's source object, model), first match; within: only trees whose
# first trunk is within that many metres of the search box get a model, the rest keep their plain shapes. ground:
# colours: flat colours for the shapes still drawn plain, by kind.
# ("polyhaven", texture folder, metres per repeat[, rgb tint]), ("colour", rgb) or ("topdown",) for the layout's own
# top-down render. The Poly Haven grounds on disk are all brownish; a tint greens the lawn.
TEXTURED = {
    "grass_trees": {"trees": [("birch", "tree_birch"), ("", "tree_oak")], "ground": ("polyhaven", "leafy_grass", 4.0, "0.55 0.95 0.4")},
    "pine_ridge": {"trees": [("", "tree_pine")], "ground": ("polyhaven", "forrest_ground_01", 4.0)},
    "winter_forest": {"trees": [("", "tree_oak_bare")], "ground": ("colour", "0.86 0.88 0.92"), "within": 10.0,
                      "colours": {"box": "0.88 0.9 0.94", "crown": "0.33 0.29 0.26", "trunk": "0.3 0.25 0.21"}},   # snow lumps, bare far trees
    "city_day": {"trees": [], "ground": ("topdown",), "colours": {"box": "0.74 0.72 0.68"}},                       # concrete
}
POLYHAVEN = ENVIRONMENTS / "polyhaven" / "textures"


def _textured(scene, layout, ground, folder):
    """(visual XML for the tree models and the ground, the layout's trees still drawn as plain shapes)."""
    cfg = TEXTURED[scene]
    ox, oy, oz = layout["frame"]["offset"]
    sb, pad = layout["search_box"], cfg.get("within")
    rows, plain, used = [], [], {}
    for k, tree in enumerate(layout["trees"]):
        model = next((m for pat, m in cfg["trees"] if pat in tree["source"].lower()), None)
        foot = tree["trunks"][0] if tree["trunks"] else None
        near = foot is not None and (pad is None or (sb["x"][0] - pad <= foot["x"] <= sb["x"][1] + pad and sb["y"][0] - pad <= foot["y"] <= sb["y"][1] + pad))
        info = json.loads((MODELS / model / "export.json").read_text()) if model and (MODELS / model / "export.json").exists() else None
        if not (model and near and info):
            plain.append(tree)
            continue
        scale = tree["height"] / info["height"]
        yaw = (k * 2.399963) % (2 * math.pi)                # the golden angle: neighbours face different ways
        used[model] = used.get(model, 0) + 1
        rows.append(f'        <visual name="tree_{k}"><pose>{foot["x"] - ox:.3f} {foot["y"] - oy:.3f} {tree["base_z"] - oz:.3f} 0 0 {yaw:.3f}</pose>'
                    f'<geometry><mesh><uri>model://{model}/meshes/{model}.obj</uri><scale>{scale:.3f} {scale:.3f} {scale:.3f}</scale></mesh></geometry>'
                    f'<material><double_sided>true</double_sided><diffuse>1 1 1 1</diffuse><ambient>1 1 1 1</ambient><specular>0 0 0 1</specular>'
                    f'<pbr><metal><albedo_map>model://{model}/meshes/{model}.png</albedo_map><roughness>1</roughness><metalness>0</metalness></metal></pbr>'
                    f'</material></visual>')
    # the ground: the same heights as the plain copy (a plane is made a 0.5 m grid of the plane's height), with UVs
    kind = cfg["ground"]
    g = ground
    if g.flat:
        n, cell = 400, 0.5
        x0, y0 = -n * cell / 2, -n * cell / 2
        heights = lambda i, j: g.z                          # noqa: E731
        nx = ny = n + 1
    else:
        x0, y0, cell, nx, ny = g.x0, g.y0, g.cell, g.nx, g.ny
        heights = lambda i, j: g.grid[i][j]                 # noqa: E731
    tex, mat = None, ""
    if kind[0] == "polyhaven":
        src = POLYHAVEN / kind[1] / f"{kind[1]}_diff_2k.jpg"
        tex = src.name
        shutil.copyfile(src, folder / "meshes" / tex)
        uv = lambda x, y: (x / kind[2], y / kind[2])        # noqa: E731
    elif kind[0] == "topdown":
        top = layout["topdown"]
        tex = "ground_topdown.png"
        shutil.copyfile(ENVIRONMENTS / scene / top["file"], folder / "meshes" / tex)
        cx, cy, metres = top["centre"][0] - ox, top["centre"][1] - oy, top["metres"]
        uv = lambda x, y: ((x - cx) / metres + 0.5, (y - cy) / metres + 0.5)   # noqa: E731
    else:
        uv = lambda x, y: (0.0, 0.0)                        # noqa: E731
    lines = ["# Generated by sim/gazebo/make_world.py --look textured; not in git"]
    for i in range(nx):
        for j in range(ny):
            lines.append(f"v {x0 + i * cell:.3f} {y0 + j * cell:.3f} {heights(i, j):.3f}")
    for i in range(nx):
        for j in range(ny):
            u, v = uv(x0 + i * cell, y0 + j * cell)
            lines.append(f"vt {u:.4f} {v:.4f}")
    lines.append("vn 0 0 1")
    for i in range(nx - 1):
        for j in range(ny - 1):
            a, b, c, d = i * ny + j + 1, (i + 1) * ny + j + 1, (i + 1) * ny + j + 2, i * ny + j + 2
            lines += [f"f {a}/{a}/1 {b}/{b}/1 {c}/{c}/1", f"f {a}/{a}/1 {c}/{c}/1 {d}/{d}/1"]
    (folder / "meshes" / "ground_textured.obj").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    if tex:
        tint = kind[3] if kind[0] == "polyhaven" and len(kind) > 3 else "1 1 1"
        mat = (f"<material><diffuse>{tint} 1</diffuse><ambient>{tint} 1</ambient><specular>0 0 0 1</specular><pbr><metal>"
               f"<albedo_map>model://{folder.name}/meshes/{tex}</albedo_map><roughness>1</roughness><metalness>0</metalness></metal></pbr></material>")
    else:
        mat = f"<material><diffuse>{kind[1]} 1</diffuse><ambient>{kind[1]} 1</ambient><specular>0 0 0 1</specular></material>"
    rows.append(f'        <visual name="ground_textured"><cast_shadows>false</cast_shadows><pose>0 0 0.01 0 0 0</pose><geometry><mesh>'
                f'<uri>model://{folder.name}/meshes/ground_textured.obj</uri></mesh></geometry>{mat}</visual>')
    return "\n".join(rows), plain, {"tree_models": used, "trees_plain": len(plain), "ground": list(kind), "ground_triangles": 2 * (nx - 1) * (ny - 1)}


def layout_world(scene, margin=0.0, min_box=None, crowns=None, figures=False, views=None, view_size=(640, 480), look=None,
                 people=None):
    """Write sim/gazebo/worlds/scene_<scene>.sdf (or scene_<scene>_views.sdf when `views` lists camera poses).
    min_box and crowns left as None take the scene's entry in SCENE_BUILD, else 0 and "slices"."""
    min_box = SCENE_BUILD.get(scene, {}).get("min_box", 0.0) if min_box is None else min_box
    crowns = SCENE_BUILD.get(scene, {}).get("crowns", "slices") if crowns is None else crowns
    layout = load_layout(scene)
    ground = LayoutGround(layout)
    drawn, solid = scene_shapes(layout, scene, margin, min_box, crowns)     # SCENE_BUILD merge_low / collide_within
    flat = views is not None
    world_name = f"scene_{scene}" + ("_views" if flat else "")
    if figures == "standable" and not flat:       # phase 10A step 6: its own world, so the plain copy stays as it is
        world_name += "_figures"
    if look == "light" and not flat:              # its own world too: the copies as built stay as they are
        world_name += "_light"
    if look == "textured" and not flat:           # its own world and mesh folder (models/look_<scene>/)
        world_name += "_textured"
    if people and figures and not flat:           # MPFB people for the figures (mpfb_figures.py): its own world too
        world_name += f"_{people}"
    if TURN_RATE_DEG_S and figures and not flat:  # S4: slower turns on the spot, its own world
        world_name += f"_turn{int(TURN_RATE_DEG_S)}"
    fig_record = None
    look_record = None
    if look == "textured" and not flat:
        folder = _model_folder(scene, prefix="look")
        extra, plain_trees, look_record = _textured(scene, layout, ground, folder)
        drawn_plain = scene_shapes(dict(layout, trees=plain_trees), scene, 0.0, min_box, crowns)[0]
        things = _things_xml(scene, drawn_plain, solid, flat, prefix="look")
        things = things.replace("      </link>\n    </model>", extra + "\n      </link>\n    </model>", 1)
        for kind, colour in TEXTURED[scene].get("colours", {}).items():   # plain shapes still drawn: colours for this scene
            things = things.replace(f"<diffuse>{SHAPE_COLOUR[kind]} 1</diffuse><ambient>{SHAPE_COLOUR[kind]} 1</ambient>",
                                    f"<diffuse>{colour} 1</diffuse><ambient>{colour} 1</ambient>")
    else:
        things = _things_xml(scene, drawn, solid, flat)
    if look == "light" and not flat:
        for kind, colour in LIGHT_COLOUR.items():
            old = f"<diffuse>{SHAPE_COLOUR[kind]} 1</diffuse><ambient>{SHAPE_COLOUR[kind]} 1</ambient>"
            things = things.replace(f'<visual name="{kind}"><geometry>', f'<visual name="{kind}">' +
                                    ('<cast_shadows>false</cast_shadows>' if kind == "crown" else "") + "<geometry>")
            things = things.replace(old, f"<diffuse>{colour} 1</diffuse><ambient>{colour} 1</ambient>")
    ground_xml = _ground_xml(scene, ground, flat)
    actors = ""
    if flat:
        text = VIEWS_TEMPLATE.format(scene=scene, world_name=world_name, ground=ground_xml, objects=things,
                                     cameras="\n".join(_camera_xml(k, pose, *view_size) for k, pose in enumerate(views)))
    else:
        if figures == "standable":                    # paths on the scene's standable map (SIM_PLAN phase 10A step 6)
            actors, fig_record = standable_figures(layout, ground, solid)
        elif figures:                                 # the shirt_lawn paths about the launch point, at ground height
            r = 9.0
            arc = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(-35, 36, 5)]
            actors = "\n".join([actor("target_blue", "actor_blue", arc, 1.0),
                                actor("crosser_green", "actor_green", [(4.5, -7.0), (4.5, 7.0)], 1.3, delay=3.0)])
            actors = _lift_waypoints(actors, ground)
        if people and actors:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            from mpfb_figures import mpfb_actors
            actors = mpfb_actors(actors, people)
        text = WORLD_TEMPLATE.format(world_name=world_name, objects=things, actors=actors)
        text = text.replace(GROUND_PLANE_XML, ground_xml, 1)
        text = text.replace("<!-- Generated by sim/gazebo/make_world.py; edit that script, not this file.",
                            f"<!-- Generated by sim/gazebo/make_world.py --layout {scene} from that scene's layout.json; not in git.\n"
                            f"     Origin: the layout's launch point; add {layout['frame']['offset']} for the Blender position.", 1)
    out = WORLD.parent / f"{world_name}.sdf"
    out.write_text(text, encoding="utf-8", newline="\n")
    kinds = {k: sum(1 for s in drawn if s[0] == k) for k in ("trunk", "crown", "box")}
    record = {"world": world_name, "scene": scene, "made": time.strftime("%Y-%m-%d %H:%M"), "layout_made": layout["made"],
              "margin": margin, "min_box": min_box, "crowns": crowns, "figures": bool(figures), "shapes": len(drawn), **kinds,
              "boxes_left_out": len(layout["boxes"]) - kinds["box"], "trees": len(layout["trees"]),
              "ground": "plane" if ground.flat else f"mesh, {(ground.nx - 1) * (ground.ny - 1) * 2} triangles",
              "offset_to_blender": layout["frame"]["offset"]}
    if SCENE_BUILD.get(scene, {}).get("merge_low") or SCENE_BUILD.get(scene, {}).get("collide_within") is not None:
        record.update(merge_low=SCENE_BUILD[scene].get("merge_low"), collide_within=SCENE_BUILD[scene].get("collide_within"),
                      collision_shapes=len(solid), boxes_left_out=0)
    if fig_record:
        record["figure_paths"] = fig_record
    if people and figures and not flat:
        from mpfb_figures import PEOPLE_SETS
        record["people"] = {"set": people, "models": PEOPLE_SETS[people]}
    if look == "light":
        record["look"] = {"name": look, "colours": LIGHT_COLOUR, "crowns_cast_shadows": False}
    elif look == "textured":
        record["look"] = {"name": look, **(look_record or {})}
    if not flat:
        (WORLD.parent / f"{world_name}.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    print(f"wrote {out.relative_to(REPO) if REPO in out.parents else out}: {len(drawn)} shapes ({kinds['trunk']} trunk and {kinds['crown']} crown cylinders, "
          f"{kinds['box']} boxes), ground {record['ground']}" + (f", collisions grown by {margin} m" if margin and not flat else ""))
    return record


def phase6_steps(theta, r=9.0, half=35, crosser_at=4.5, crosser_half=7.0):
    """The shirt_turns paths (main() below) turned by theta radians about the launch point: the target walks an arc of
    radius r from theta-half to theta+half degrees and back, and at each end walks 2.5 m in, stands facing the drone 3 s,
    turns its back, walks out and stands 8 s facing away; the crosser walks across at crosser_at metres."""
    d0 = math.degrees(theta)
    arc = [(r * math.cos(math.radians(d0 + a)), r * math.sin(math.radians(d0 + a))) for a in range(-half, half + 1, 5)]

    def radial(a_deg, r0, r1):
        a = math.radians(a_deg)
        return [(r0 * math.cos(a), r0 * math.sin(a)), (r1 * math.cos(a), r1 * math.sin(a))]

    def turnaround(a_deg):
        out_yaw = math.radians(a_deg)
        return [("walk", radial(a_deg, r, r - 2.5), 0.8), ("stand", out_yaw + math.pi, 3.0),
                ("walk", radial(a_deg, r - 2.5, r), 0.8), ("stand", out_yaw, 8.0)]

    steps = [("walk", arc, 1.0)] + turnaround(d0 + half) + [("walk", arc[::-1], 1.0)] + turnaround(d0 - half)
    c, s = math.cos(theta), math.sin(theta)
    cross = [(crosser_at * c + crosser_half * s, crosser_at * s - crosser_half * c),
             (crosser_at * c - crosser_half * s, crosser_at * s + crosser_half * c)]
    return steps, cross


def _wp_tuples(wps):
    out = []
    for w in wps:
        t = float(w.split("<time>")[1].split("<")[0])
        x, y, _z, _r, _p, yaw = (float(v) for v in w.split("<pose>")[1].split("<")[0].split())
        out.append((t, x, y, yaw))
    return out


def _at(wp, t):
    t = t % wp[-1][0] if wp[-1][0] > 0 else 0.0
    for a, b in zip(wp, wp[1:]):
        if a[0] <= t <= b[0]:
            f = 0.0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
            return a[1] + f * (b[1] - a[1]), a[2] + f * (b[2] - a[2])
    return wp[-1][1], wp[-1][2]


def standable_figures(layout, ground, shapes, hover=2.5, clearance=0.5, step_deg=5, max_hide=1.5, dt=0.2):
    """The phase 6 paths fitted to a scene copy: try every direction (step_deg apart) and a list of sizes (the
    shirt_turns sizes first: arc radius 9, 8, 10, 7 or 11 m, +-35 deg, crosser +-7 m; then narrower ones), keep those
    where every point of both paths is on the standable map and at least `clearance` from every shape, and pick the one
    where trees hide the target from a camera hovering `hover` m over the launch point for the shortest longest stretch
    (then the smallest share). Hidden = more than half of the target's body covered (tools/actor_truth.body_cover, the
    rule tools/truth_bridge.py uses in the scene copies), checked every dt seconds of its lap. Stops at the first size
    whose best direction keeps every hide to max_hide seconds or less. Returns (actor XML lifted to the ground, record).
    (First version, 2026-12-08: hidden = the line to the torso centre blocked; in Pine Ridge the detector then lost the
    target for over 3 s where that rule predicted 2.8 s, phase 10A step 6.)"""
    sys.path.insert(0, str(REPO / "tools"))
    from actor_truth import body_cover, BODY_COVER_HIDDEN
    st = layout["standable"]
    ox, oy, _ = layout["frame"]["offset"]
    grown = [s[:3] + (s[3] - clearance, s[4] + clearance, s[5] + clearance) + tuple(s[6:]) if s[0] != "box" else
             s[:3] + (s[3] - clearance, s[4] + clearance, s[5] + 2 * clearance, s[6] + 2 * clearance, s[7]) for s in shapes]
    # the shapes as the truth bridge reads them from the world: upright cylinders, and boxes (axis-aligned round a turned box)
    cylinders = [((s[1], s[2], (s[3] + s[4]) / 2), s[5], s[4] - s[3]) for s in shapes if s[0] != "box"]
    boxes = [("box", (s[1], s[2], (s[3] + s[4]) / 2),
              (abs(s[5] * math.cos(s[7])) + abs(s[6] * math.sin(s[7])), abs(s[5] * math.sin(s[7])) + abs(s[6] * math.cos(s[7])), s[4] - s[3]))
             for s in shapes if s[0] == "box"]

    def standable(x, y):
        i, j = round((x + ox - st["x0"]) / st["cell"]), round((y + oy - st["y0"]) / st["cell"])
        return 0 <= i < st["nx"] and 0 <= j < st["ny"] and st["rows"][i][j] == "1"

    def clear(x, y):
        g = ground.height(x, y)
        return g is not None and not any(inside_shape(s, x, y, g + z) for s in grown for z in (0.2, 0.9, 1.7)
                                         if abs(s[1] - x) < 15 and abs(s[2] - y) < 15)

    cam = (0.12, 0.03, hover + 0.242)                 # the camera over the launch point (PX4 holds height above it)

    def hidden(x, y):
        return body_cover(cam, x, y, ground.height(x, y) or 0.0, cylinders, boxes) > BODY_COVER_HIDDEN

    best = None
    tried = ok = 0
    # the shirt_turns sizes first; narrower ones only if nothing fits or every fit hides the target too long (Pine
    # Ridge's launch point is at the edge of its terrain, where few directions have standable ground 9 m out)
    sizes = ([(r, 35, 7.0) for r in (9.0, 8.0, 10.0, 7.0, 11.0)] + [(r, 25, 5.0) for r in (9.0, 8.0, 10.0, 7.0, 11.0, 6.0)]
             + [(r, 20, 4.0) for r in (9.0, 8.0, 10.0, 7.0, 6.0)] + [(r, 15, 3.0) for r in (8.0, 7.0, 6.0, 9.0)])
    # the crosser: the size's own line at 4.5 m first, then other distances and shorter lines (any line square to the
    # view and centred on it crosses between drone and target); the first one standable and clear is taken
    def crosser_for(theta, r, cross_half):
        for at in (4.5, 3.5, 5.5, 6.5):
            if at > r - 3.0:
                continue
            for ch in sorted({cross_half, 5.0, 4.0, 3.0}, reverse=True):
                if ch > cross_half:
                    continue
                cross = phase6_steps(theta, r, 5, crosser_at=at, crosser_half=ch)[1]
                if all(standable(x, y) and clear(x, y) for x, y in densify(cross)):
                    return cross, at, ch
        return None

    for r, half, cross_half in sizes:
        if best is not None and best[0][0] * dt <= max_hide:
            break                                     # a size with a short enough hide: stop at the first one
        for deg in range(0, 360, step_deg):
            tried += 1
            theta = math.radians(deg)
            steps, _ = phase6_steps(theta, r, half, crosser_half=cross_half)
            wps, period = timeline_waypoints(steps)
            wp = _wp_tuples(wps)
            pts = [(w[1], w[2]) for w in wp]
            if not all(standable(x, y) for x, y in pts) or not all(clear(x, y) for x, y in pts):
                continue
            found = crosser_for(theta, r, cross_half)
            if found is None:
                continue
            cross, cross_at, cross_len = found
            ok += 1
            run = longest = n_hid = 0
            n = int(period / dt)
            for k in range(n):
                if hidden(*_at(wp, k * dt)):
                    run += 1
                    n_hid += 1
                    longest = max(longest, run)
                else:
                    run = 0
            key = (longest, n_hid)
            if best is None or key < best[0]:
                best = (key, r, deg, steps, cross, period, n, half, cross_len, cross_at)
    if best is None:
        raise SystemExit(f"no direction or radius fits the phase 6 paths on this scene's standable map ({tried} tried)")
    (longest, n_hid), r, deg, steps, cross, period, n, half, cross_half, cross_at = best
    wps, period = timeline_waypoints(steps)
    actors = "\n".join([actor_xml("target_blue", "actor_blue", wps, period),
                        actor("crosser_green", "actor_green", cross, 1.3, delay=3.0)])
    record = {"rule": "phase 6 paths (shirt_turns) turned to fit: every point standable and clear of shapes by "
                      f"{clearance} m; hidden = over {BODY_COVER_HIDDEN:.0%} of the body covered (actor_truth.body_cover)",
              "arc_radius_m": r, "arc_half_angle_deg": half, "crosser_half_length_m": cross_half, "crosser_at_m": cross_at,
              "facing_deg_gazebo": deg,
              "drone_start_heading_deg_px4": (90 - deg) % 360, "hover_m": hover, "target_lap_s": round(period, 1),
              "target_longest_hidden_s": round(longest * dt, 1), "target_hidden_share": round(n_hid / max(n, 1), 3),
              "max_hide_asked_s": max_hide, "directions_tried": tried, "directions_fitting": ok}
    print(f"figure paths: arc radius {r} m, +-{half} deg, crosser +-{cross_half} m at {cross_at} m, facing {deg} deg (PX4 heading {(90 - deg) % 360}), "
          f"{ok} of {tried} direction-size pairs fit; target over half hidden by trees {n_hid / max(n, 1):.1%} of its {period:.0f} s "
          f"lap, longest {longest * dt:.1f} s (asked: {max_hide} s or less)")
    return _lift_waypoints(actors, ground), record


def _lift_waypoints(actors, ground):
    """Put each walking-figure waypoint 1 m above the layout's ground instead of 1 m above zero."""
    out = []
    for line in actors.split("\n"):
        if "<waypoint>" in line:
            head, pose = line.split("<pose>")
            x, y, _, rest = pose.split(" ", 3)
            line = f"{head}<pose>{x} {y} {1.0 + (ground.height(float(x), float(y)) or 0.0):.3f} {rest}"
        out.append(line)
    return "\n".join(out)


def layout_main():
    ap = argparse.ArgumentParser(description="Gazebo world of plain shapes from a Blender scene's layout.json")
    ap.add_argument("--layout", required=True, help="scene folder name under sim/environments, e.g. grass_trees")
    ap.add_argument("--margin", type=float, default=0.0, help="collision shapes are this much larger than the drawn ones, metres")
    ap.add_argument("--min-box", type=float, help="leave out boxes that rise less than this, metres (thinning; default: the "
                    "scene's entry in SCENE_BUILD, else 0)")
    ap.add_argument("--crowns", choices=("slices", "simple"), help="simple: one trunk and one crown cylinder per tree (default: slices)")
    ap.add_argument("--figures", action="store_true", help="add the two walking figures on the shirt_lawn paths")
    ap.add_argument("--look", choices=("light", "textured"), help="light: brighter trunks and crowns, crowns casting no shadows "
                    "(camera only; world name gets _light); textured: trees drawn with the textured models from export_trees.py "
                    "and a textured ground, collisions unchanged (world name gets _textured; see TEXTURED)")
    ap.add_argument("--figure-paths", choices=("lawn", "standable"), default="lawn",
                    help="standable: the phase 6 paths (target arc with turnarounds, crosser) fitted to the scene's "
                         "standable map, in scene_<scene>_figures.sdf (SIM_PLAN phase 10A step 6)")
    ap.add_argument("--people", choices=("mpfb", "mpfb_lookalike", "mpfb_blue", "mpfb_print"),
                    help="MPFB people instead of the stock figures: the shirt wearer as the target and an MPFB crosser "
                         "(sim/gazebo/mpfb_figures.py; world name gets _<set>; figures from export_shirt_person.py)")
    ap.add_argument("--turn-rate", type=float, help="figures turn on the spot at most this many degrees a second (S4); world name gets _turn<N>")
    a = ap.parse_args()
    if a.turn_rate:
        global TURN_RATE_DEG_S
        TURN_RATE_DEG_S = a.turn_rate
    figures = "standable" if a.figure_paths == "standable" else a.figures
    if figures and not (MODELS / "actor_blue" / "meshes" / "walk.dae").exists():
        make_models()
    layout_world(a.layout, a.margin, a.min_box, a.crowns, figures, look=a.look, people=a.people)


# ---------- site mode: a world from the site file (SIM_PLAN phase 10, step 2) ----------
SITE_FILE = REPO / "sources" / "downloads" / "boundaries" / "site.json"
SITE_COLOUR = {"house_area": "0.95 0.75 0.10", "forest_area": "0.05 0.30 0.85", "route": "0.95 0.95 0.95",
               "corridor": "0.85 0.35 0.10", "house": "0.72 0.56 0.46"}


def _site_poly_inside(poly, x, y):
    c = False
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            c = not c
    return c


def fill_trunks(poly, spacing, seed=1, radius=(0.10, 0.25), height=12.0, misses=4000):
    """Random trunks inside a polygon, no two centres closer than `spacing` (dart throwing until `misses` darts in a
    row find no room, which leaves the polygon about as full as that spacing allows). Returns layout_shapes() tuples
    ("trunk", x, y, 0, height, r) on flat ground."""
    import random
    rng = random.Random(seed)
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    cell = spacing / math.sqrt(2)
    grid, out, miss = {}, [], 0
    while miss < misses:
        x, y = rng.uniform(min(xs), max(xs)), rng.uniform(min(ys), max(ys))
        if not _site_poly_inside(poly, x, y):
            continue
        gx, gy = int(math.floor(x / cell)), int(math.floor(y / cell))
        if any(math.hypot(x - q[0], y - q[1]) < spacing
               for i in range(gx - 2, gx + 3) for j in range(gy - 2, gy + 3) for q in grid.get((i, j), ())):
            miss += 1
            continue
        miss = 0
        grid.setdefault((gx, gy), []).append((x, y))
        out.append(("trunk", x, y, 0.0, height, rng.uniform(*radius)))
    return out


def _outline_boxes(points, closed=True, width=0.3, height=0.03):
    """A ring (or line) of points as thin flat boxes lying on the ground, one per edge, centred on the edge."""
    out = []
    n = len(points)
    for k in range(n if closed else n - 1):
        (x0, y0), (x1, y1) = points[k], points[(k + 1) % n]
        out.append(("box", (x0 + x1) / 2, (y0 + y1) / 2, 0.005, 0.005 + height, math.hypot(x1 - x0, y1 - y0), width,
                    math.atan2(y1 - y0, x1 - x0)))
    return out


def _read_outline_obj(path):
    """Edge centre lines back from an outline mesh written by _write_shapes_mesh: each box is 8 vertices, the bottom
    four first, corners in the order (-,-), (+,-), (+,+), (-,+) of (length, width)."""
    v = [tuple(float(t) for t in line.split()[1:3]) for line in path.read_text(encoding="utf-8").splitlines() if line.startswith("v ")]
    segs = []
    for k in range(0, len(v), 8):
        a, b, c, d = v[k:k + 4]
        segs.append((((a[0] + d[0]) / 2, (a[1] + d[1]) / 2), ((b[0] + c[0]) / 2, (b[1] + c[1]) / 2)))
    return segs


def _seg_dist(a, b, c, d):
    def ps(p, s, e):
        dx, dy = e[0] - s[0], e[1] - s[1]
        L = dx * dx + dy * dy
        t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - s[0]) * dx + (p[1] - s[1]) * dy) / L))
        return math.hypot(p[0] - s[0] - t * dx, p[1] - s[1] - t * dy)
    return min(ps(a, c, d), ps(b, c, d), ps(c, a, b), ps(d, a, b))


def site_world(name="home", fill=None, fill_area="forest_area", seed=1, trunk_height=12.0, trunk_radius=(0.10, 0.25),
               site_file=SITE_FILE):
    """Write sim/gazebo/worlds/site_<name>.sdf from the site file: origin at the launch point (x east, y north), the
    world's latitude and longitude set to the launch point so PX4's GPS home and the geofence plans agree, both areas
    and the patrol route drawn on the ground (no collision), the placeholder house block, the surveyed trunks, and
    with `fill` random trunks `fill` metres apart in `fill_area`. All of it locates the house: not in git."""
    if not site_file.exists():
        raise SystemExit(f"no {site_file}: run tools/kml_site.py first")
    site = json.loads(site_file.read_text(encoding="utf-8"))
    world_name = f"site_{name}"
    folder = _model_folder(name, "site")
    drawn = []
    for t in site.get("trees", []):                 # the survey: x, y, trunk_d_m, height_m (optional)
        drawn.append(("trunk", t["x"], t["y"], 0.0, t.get("height_m", trunk_height), t["trunk_d_m"] / 2))
    if fill:
        drawn += fill_trunks(site["polygons"][fill_area], fill, seed, trunk_radius, trunk_height)
    hb = site["house_block"]
    house = ("box", hb["x"], hb["y"], 0.0, hb["roof_m"], hb["length_m"], hb["width_m"], math.radians(hb["yaw_deg"]))
    things = _things_xml(name, drawn, drawn, False, "site") if drawn else ""
    # the house block: its own model, so its placeholder status shows in the world file
    pose, geometry = _shape_xml(house)
    house_xml = f"""    <!-- HOUSE BLOCK: PLACEHOLDER, NOT MEASURED ({hb['length_m']} x {hb['width_m']} m, roof {hb['roof_m']} m). Replace with the taped house. -->
    <model name="house_block_placeholder">
      <static>true</static>
      <link name="link">
        <collision name="collision">{pose}{geometry}</collision>
        <visual name="visual">{pose}{geometry}<material><diffuse>{SITE_COLOUR['house']} 1</diffuse><ambient>{SITE_COLOUR['house']} 1</ambient></material></visual>
      </link>
    </model>"""
    outlines = {"house_area": _outline_boxes(site["polygons"]["house_area"]),
                "forest_area": _outline_boxes(site["polygons"]["forest_area"]),
                "route": _outline_boxes(site["routes"]["house_patrol"]["points"], width=0.15)}
    rows = ['    <model name="site_outlines">', "      <static>true</static>", '      <link name="link">',
            "        <!-- drawn only: no collision -->"]
    for kind, boxes in outlines.items():
        _write_shapes_mesh(folder / "meshes" / f"outline_{kind}.obj", boxes, sides=4)
        rows.append(f'        <visual name="{kind}"><cast_shadows>false</cast_shadows><geometry><mesh><uri>model://{folder.name}/meshes/outline_{kind}.obj</uri></mesh></geometry>'
                    f"<material><diffuse>{SITE_COLOUR[kind]} 1</diffuse><ambient>{SITE_COLOUR[kind]} 1</ambient><emissive>{SITE_COLOUR[kind]} 1</emissive></material></visual>")
    outline_xml = "\n".join(rows + ["      </link>", "    </model>"])
    text = WORLD_TEMPLATE.format(world_name=world_name, objects="\n".join(x for x in (outline_xml, house_xml, things) if x), actors="")
    lat0, lon0 = site["launch"]["lat"], site["launch"]["lon"]
    for old, new in (("<latitude_deg>47.397971057728974</latitude_deg>", f"<latitude_deg>{lat0:.9f}</latitude_deg>"),
                     ("<longitude_deg>8.546163739800146</longitude_deg>", f"<longitude_deg>{lon0:.9f}</longitude_deg>")):
        if old not in text:
            raise SystemExit("WORLD_TEMPLATE's spherical coordinates changed; update site_world()")
        text = text.replace(old, new, 1)
    text = text.replace("<!-- Generated by sim/gazebo/make_world.py; edit that script, not this file.",
                        f"<!-- Generated by sim/gazebo/make_world.py --site from sources/downloads/boundaries/site.json; NOT IN GIT:\n"
                        f"     its latitude and longitude locate the owner's house. Origin: the launch point; x east, y north.", 1)
    out = WORLD.parent / f"{world_name}.sdf"
    out.write_text(text, encoding="utf-8", newline="\n")
    record = {"world": world_name, "made": time.strftime("%Y-%m-%d %H:%M"), "site_made": site["made"],
              "house_block": "placeholder, not measured", "surveyed_trunks": len(site.get("trees", [])),
              "fill": {"area": fill_area, "spacing_m": fill, "seed": seed, "trunks": len(drawn) - len(site.get("trees", [])),
                       "trunk_height_m": trunk_height, "trunk_radius_m": list(trunk_radius)} if fill else None}
    record["check"] = site_check(folder, site, drawn)
    (WORLD.parent / f"{world_name}.json").write_text(json.dumps(record, indent=1), encoding="utf-8")
    c = record["check"]
    print(f"wrote {out.relative_to(REPO)}: house block (PLACEHOLDER, not measured), {len(drawn)} trunks"
          + (f" ({record['fill']['trunks']} random, {fill} m apart in the {fill_area})" if fill else ""))
    print(f"check from the world's outline meshes: house area {c['house_perimeter_m']:.2f} m around (KML {c['kml_house_perimeter_m']:.2f}), "
          f"gap {c['gap_m']:.2f} m (KML {c['kml_gap_m']:.2f}), forest {c['forest_extent_m'][0]:.1f} x {c['forest_extent_m'][1]:.1f} m "
          f"east-west x north-south (KML {c['kml_forest_extent_m'][0]:.1f} x {c['kml_forest_extent_m'][1]:.1f}), forest "
          f"{c['forest_perimeter_m']:.2f} m around; launch point inside the house area {c['launch_inside_house_area']}, "
          f"{c['launch_to_house_block_m']:.1f} m from the block" + (f"; trunks: least spacing {c['least_trunk_spacing_m']:.2f} m, "
                                                                    f"all inside {c['trunks_inside_fill_area']}" if fill else ""))
    return record


def site_check(folder, site, drawn):
    """Distances read back from the outline meshes the world draws, against the site file's figures from the KML."""
    h = _read_outline_obj(folder / "meshes" / "outline_house_area.obj")
    f = _read_outline_obj(folder / "meshes" / "outline_forest_area.obj")
    fx = [p[0] for s in f for p in s]
    fy = [p[1] for s in f for p in s]
    hb = site["house_block"]
    c, s = math.cos(math.radians(hb["yaw_deg"])), math.sin(math.radians(hb["yaw_deg"]))
    u, v = -hb["x"] * c - hb["y"] * s, hb["x"] * s - hb["y"] * c          # launch point in the block's own axes
    out = {"house_perimeter_m": round(sum(math.dist(*e) for e in h), 3),
           "forest_perimeter_m": round(sum(math.dist(*e) for e in f), 3),
           "gap_m": round(min(_seg_dist(*a, *b) for a in h for b in f), 3),
           "forest_extent_m": [round(max(fx) - min(fx), 2), round(max(fy) - min(fy), 2)],
           "kml_house_perimeter_m": site["figures"]["house_area"]["perimeter_m"],
           "kml_gap_m": site["figures"]["between"]["nearest_edges_m"],
           "kml_forest_extent_m": site["figures"]["forest_area"]["extent_east_north_m"],
           "launch_inside_house_area": _site_poly_inside(site["polygons"]["house_area"], 0.0, 0.0),
           "launch_to_house_block_m": round(math.hypot(max(abs(u) - hb["length_m"] / 2, 0), max(abs(v) - hb["width_m"] / 2, 0)), 2)}
    trunks = [d for d in drawn if d[0] == "trunk"]
    if trunks:
        out["least_trunk_spacing_m"] = round(min((math.hypot(a[1] - b[1], a[2] - b[2]) for i, a in enumerate(trunks) for b in trunks[i + 1:]),
                                                 default=math.inf), 3)
        out["trunks_inside_fill_area"] = all(_site_poly_inside(site["polygons"]["forest_area"], t[1], t[2]) for t in trunks)
    return out


def site_main():
    ap = argparse.ArgumentParser(description="Gazebo world from the site file (tools/kml_site.py)")
    ap.add_argument("--site", nargs="?", const=str(SITE_FILE), default=str(SITE_FILE), help="site.json (default: sources/downloads/boundaries/site.json)")
    ap.add_argument("--name", default="home", help="world name: sim/gazebo/worlds/site_<name>.sdf (default home)")
    ap.add_argument("--fill", type=float, help="fill an area with random trunks this far apart, metres")
    ap.add_argument("--fill-area", default="forest_area", choices=("forest_area", "house_area"))
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--trunk-height", type=float, default=12.0)
    ap.add_argument("--trunk-radius", default="0.10,0.25", help="random trunk radius range, metres")
    a = ap.parse_args()
    site_world(a.name, a.fill, a.fill_area, a.seed, a.trunk_height, tuple(float(v) for v in a.trunk_radius.split(",")), Path(a.site))


def main():
    make_models()
    r = 9.0
    arc = [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(-35, 36, 5)]
    crossing = [(4.5, -7.0), (4.5, 7.0)]
    actors = "\n".join([actor("target_blue", "actor_blue", arc, 1.0),
                        actor("crosser_green", "actor_green", crossing, 1.3, delay=3.0)])
    objects = "\n".join([box("hide_box", 6.5, 2.5, 0.8, 1.2, 2.0, "0.45 0.42 0.38"),
                         box("far_box", 14.0, -3.0, 1.0, 1.0, 1.0, "0.35 0.35 0.40")])
    WORLD.parent.mkdir(parents=True, exist_ok=True)
    WORLD.write_text(WORLD_TEMPLATE.format(world_name="shirt_lawn", objects=objects, actors=actors),
                     encoding="utf-8", newline="\n")

    # Phase 6 world: the same arc and crosser, but at each end of the arc the target walks 2.5 m toward the
    # drone, stands facing it 3 s, turns its back, walks back out and stands facing away 8 s (about 11 s with its back
    # to the camera per turnaround, two per lap) for the lock-and-remember tests.
    def radial(angle_deg, r0, r1):
        a = math.radians(angle_deg)
        return [(r0 * math.cos(a), r0 * math.sin(a)), (r1 * math.cos(a), r1 * math.sin(a))]

    def turnaround(angle_deg):
        out_yaw = math.radians(angle_deg)  # facing away from the drone at the origin
        return [("walk", radial(angle_deg, r, r - 2.5), 0.8), ("stand", out_yaw + math.pi, 3.0),
                ("walk", radial(angle_deg, r - 2.5, r), 0.8), ("stand", out_yaw, 8.0)]

    steps = ([("walk", arc, 1.0)] + turnaround(35) + [("walk", arc[::-1], 1.0)] + turnaround(-35))
    wps, period = timeline_waypoints(steps)
    turns_actors = "\n".join([actor_xml("target_blue", "actor_blue", wps, period),
                              actor("crosser_green", "actor_green", crossing, 1.3, delay=3.0)])
    # Hiding box narrowed from 1.2 m to 0.7 m across for this world: the detector loses a partly hidden figure well
    # before its torso point is covered, so the 1.2 m box hid the target from the detector for about 3 s (up to
    # 3.4 s, longer than the node's 3 s timeout), against the planned 2 s (phase 6 runs, 2026-12-05).
    turns_objects = "\n".join([box("hide_box", 6.5, 2.5, 0.8, 0.7, 2.0, "0.45 0.42 0.38"),
                                box("far_box", 14.0, -3.0, 1.0, 1.0, 1.0, "0.35 0.35 0.40")])
    turns = WORLD.parent / "shirt_turns.sdf"
    turns.write_text(WORLD_TEMPLATE.format(world_name="shirt_turns", objects=turns_objects, actors=turns_actors),
                     encoding="utf-8", newline="\n")
    # Slow follow world (STAGED_PLAN Stage 5, added 2026-12-08). The drone hovers at 5 m over the origin; the target
    # stands 9 m ahead with its back to it, then walks a closed loop of about 88 m: straight out 15 m, stops 4 s,
    # on out 16 m a little faster, 16 m to the left, 24 m back across in front of the drone, stops 4 s, and back to
    # the start. The crosser walks across the outbound leg between drone and target; a box beside the left-hand leg
    # comes between drone and target for a moment.
    follow_steps = [("start", 9.0, 0.0, 0.0), ("stand", 0.0, 6.0),
                    ("walk", [(9.0, 0.0), (24.0, 0.0)], 1.0), ("stand", 0.0, 4.0),
                    ("walk", [(24.0, 0.0), (40.0, 0.0)], 1.2),
                    ("walk", [(40.0, 0.0), (40.0, 16.0)], 1.0),
                    ("walk", [(40.0, 16.0), (16.0, 16.0)], 1.0), ("stand", math.pi, 4.0),
                    ("walk", [(16.0, 16.0), (9.0, 0.0)], 1.0), ("face", 0.0)]
    fwps, fperiod = timeline_waypoints(follow_steps)
    follow_actors = "\n".join([actor_xml("target_blue", "actor_blue", fwps, fperiod),
                               actor("crosser_green", "actor_green", [(21.0, -7.0), (21.0, 7.0)], 1.3, delay=8.0)])
    follow_objects = box("hide_box", 36.0, 7.5, 0.8, 0.8, 2.0, "0.45 0.42 0.38")
    follow = WORLD.parent / "shirt_follow.sdf"
    follow.write_text(WORLD_TEMPLATE.format(world_name="shirt_follow", objects=follow_objects, actors=follow_actors),
                      encoding="utf-8", newline="\n")
    print(f"royal blue (linear) {ROYAL_BLUE}; wrote {WORLD.relative_to(REPO)}, {turns.relative_to(REPO)} "
          f"(target lap {period:.1f} s), {follow.relative_to(REPO)} (target lap {fperiod:.1f} s) and models in "
          f"{MODELS.relative_to(REPO)}")


if __name__ == "__main__":
    if "--site" in sys.argv:
        site_main()
    elif "--layout" in sys.argv:
        layout_main()
    else:
        main()
