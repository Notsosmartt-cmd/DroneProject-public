"""True positions of the walking figures ("actors") in a Gazebo world, from their scripted waypoints.

Gazebo Harmonic does not publish actor positions on the world's pose topics: an actor's position is worked out
from its <script> trajectory and the simulation clock wherever it is drawn. This module does the same from the
world SDF, so the truth is the scripted path at a given simulation time.

    python3 -I tools/actor_truth.py sim/gazebo/worlds/shirt_lawn.sdf <sim time s> [<sim time s> ...]

Interpolation here is straight-line between waypoints (yaw switches at each waypoint). Gazebo may smooth between
waypoints; checked against the camera image in docs/SIM_SETUP.md (phase 3).
"""
import bisect
import math
import os
import re
import sys
import xml.etree.ElementTree as ET


class Trajectory:
    def __init__(self, name, waypoints, loop, delay):
        self.name = name
        self.times = [w[0] for w in waypoints]
        self.poses = [w[1] for w in waypoints]  # (x, y, z, yaw)
        self.loop = loop
        self.delay = delay
        self.period = self.times[-1]

    def pose_at(self, t):
        """(x, y, z, yaw) at simulation time t (seconds)."""
        s = max(0.0, t - self.delay)
        if self.loop and self.period > 0:
            s %= self.period
        s = min(s, self.period)
        i = max(1, bisect.bisect_right(self.times, s))
        if i >= len(self.times):
            return self.poses[-1]
        t0, t1 = self.times[i - 1], self.times[i]
        a = 0.0 if t1 == t0 else (s - t0) / (t1 - t0)
        p0, p1 = self.poses[i - 1], self.poses[i]
        x, y, z = (p0[k] + a * (p1[k] - p0[k]) for k in range(3))
        return x, y, z, p0[3] if a < 1.0 else p1[3]


def _root(world_sdf):
    """The world's XML root. Comments are dropped first: the scene copies' header comment holds "--layout", which
    Gazebo accepts but strict XML parsers do not ("--" inside a comment)."""
    text = open(world_sdf, encoding="utf-8").read()
    return ET.fromstring(re.sub(r"<!--.*?-->", "", text, flags=re.S))


def load_actors(world_sdf):
    actors = {}
    for actor in _root(world_sdf).iter("actor"):
        script = actor.find("script")
        loop = (script.findtext("loop") or "true").strip() == "true"
        delay = float(script.findtext("delay_start") or 0.0)
        wps, start = [], 0.0
        # Gazebo plays an actor's trajectories one after another in order, each timed from its own start (the MPFB
        # figures, sim/gazebo/mpfb_figures.py, cut the path into walking and standing trajectories); chain them
        for traj in script.findall("trajectory"):
            times = []
            for wp in traj.iter("waypoint"):
                x, y, z, _r, _p, yaw = (float(v) for v in wp.findtext("pose").split())
                times.append(float(wp.findtext("time")))
                wps.append((start + times[-1], (x, y, z, yaw)))
            start += max(times) if times else 0.0
        actors[actor.get("name")] = Trajectory(actor.get("name"), wps, loop, delay)
    return actors


FIGURE_SIZE = (1.80, 0.55)  # Gazebo's stock actor: top of the head and width with the arms swinging, metres


def figure_sizes(world_sdf):
    """{actor name: (height m, width m)}: from the figure.json beside an MPFB figure's model (written by
    sim/gazebo/export_shirt_person.py), else the stock actor's FIGURE_SIZE."""
    import json
    models = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sim", "gazebo", "models")
    out = {}
    for actor in _root(world_sdf).iter("actor"):
        uri = actor.findtext("skin/filename") or ""
        m = re.match(r"model://([^/]+)/", uri)
        info = os.path.join(models, m.group(1), "figure.json") if m else ""
        if info and os.path.exists(info):
            d = json.load(open(info, encoding="utf-8"))
            out[actor.get("name")] = (d["height_m"], d["width_m"])
        else:
            out[actor.get("name")] = FIGURE_SIZE
    return out


# The drone camera: where it sits on the body, and its lens and tilt.
# Place: PX4 v1.18.0's x500_mono_cam has it 0.12 m forward, 0.03 m left, 0.242 m up from base_link, looking along +x.
# Another drone model sets its own offset in DRONE_CAM_OFFSET="forward,left,up" (the QAV250 model: 0.08,0,0.01;
# tools/scene_phase6.sh sets it).
# Lens and tilt: the shared flight profile (sim/flight_profile.json through tools/flight_profile.py: the AI Camera's
# 66.3 degrees, 1280 x 960, tilted down). DRONE_CAM=stock in the environment gives PX4's own mono_cam instead
# (fx = fy = 539.94 px, level; camera_info, phase 1), which every run before 2026-12-09 21:00 was flown with.
CAM_OFFSET = tuple(float(v) for v in os.environ.get("DRONE_CAM_OFFSET", "0.12,0.03,0.242").split(","))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flight_profile  # noqa: E402

CAMERA = flight_profile.camera()
FX, CX, CY = CAMERA["fx"], CAMERA["cx"], CAMERA["cy"]
TILT_DOWN = math.radians(CAMERA["tilt_down_deg"])
_COS_T, _SIN_T = math.cos(TILT_DOWN), math.sin(TILT_DOWN)


def _pixel(fwd, left, up):
    """Pixel of a point given in the body frame from the camera's place (forward, left, up), through the tilted lens:
    (u, v, depth along the lens axis), or None when the point is not in front of the lens."""
    depth = fwd * _COS_T - up * _SIN_T
    if depth <= 0.1:
        return None
    cam_up = fwd * _SIN_T + up * _COS_T
    return CX - FX * left / depth, CY - FX * cam_up / depth, depth


def project(point, drone_xyz=(0.0, 0.0, 0.0), drone_yaw=0.0):
    """Pixel (u, v) of a world point seen by the camera of a level drone, or None if behind it."""
    c, s = math.cos(drone_yaw), math.sin(drone_yaw)
    cam = (drone_xyz[0] + c * CAM_OFFSET[0] - s * CAM_OFFSET[1],
           drone_xyz[1] + s * CAM_OFFSET[0] + c * CAM_OFFSET[1],
           drone_xyz[2] + CAM_OFFSET[2])
    dx, dy, dz = (point[k] - cam[k] for k in range(3))
    px = _pixel(c * dx + s * dy, -s * dx + c * dy, dz)
    return px[:2] if px else None


def project_full(point, drone_xyz, drone_quat):
    """Pixel (u, v) of a world point for the camera of a drone in any attitude, its depth along the lens axis and its
    distance along the body's nose (both metres), or None if not in front of the lens. drone_quat is (w, x, y, z),
    Gazebo world frame (x forward at spawn, y left, z up); the camera is fixed to the body, looking along body +x and
    tilted down by the profile's angle. With a level lens the depth and the nose distance are the same number."""
    w, x, y, z = drone_quat
    # rotation matrix body -> world
    r = ((1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)),
         (2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)),
         (2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)))
    d = [point[k] - drone_xyz[k] for k in range(3)]
    body = [sum(r[i][k] * d[i] for i in range(3)) for k in range(3)]  # world -> body: R^T d
    fwd, left, up = (body[k] - CAM_OFFSET[k] for k in range(3))
    px = _pixel(fwd, left, up)
    return (px[0], px[1], px[2], fwd) if px else None


def load_boxes(world_sdf):
    """Axis-aligned static boxes in the world (name, centre, size), for line-of-sight checks."""
    boxes = []
    for model in _root(world_sdf).iter("model"):
        size = model.find("./link/collision/geometry/box/size")
        pose = model.findtext("pose")
        if size is None or pose is None:
            continue
        c = [float(v) for v in pose.split()[:3]]
        s = [float(v) for v in size.text.split()]
        boxes.append((model.get("name"), c, s))
    return boxes


def load_cylinders(world_sdf):
    """Upright static cylinder collisions in the world (centre, radius, length): the trunks and crowns of a scene copy
    (make_world.py --layout puts them all in one model, each collision with its own pose), for line-of-sight checks.
    Model rotation is ignored (the copies' model sits unrotated at the origin)."""
    out = []
    for model in _root(world_sdf).iter("model"):
        mp = [float(v) for v in (model.findtext("pose") or "0 0 0").split()[:3]]
        for col in model.iter("collision"):
            cyl = col.find("geometry/cylinder")
            if cyl is None:
                continue
            p = [float(v) for v in (col.findtext("pose") or "0 0 0").split()[:3]]
            out.append(((mp[0] + p[0], mp[1] + p[1], mp[2] + p[2]), float(cyl.findtext("radius")), float(cyl.findtext("length"))))
    return out


def segment_hits_cylinder(a, b, centre, radius, length):
    """True if the segment a-b passes through the upright cylinder (centre is its middle)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    fx, fy = a[0] - centre[0], a[1] - centre[1]
    qa = dx * dx + dy * dy
    qb = 2 * (fx * dx + fy * dy)
    qc = fx * fx + fy * fy - radius * radius
    if qa < 1e-12:
        if qc > 0:
            return False
        t0, t1 = 0.0, 1.0
    else:
        disc = qb * qb - 4 * qa * qc
        if disc < 0:
            return False
        r = math.sqrt(disc)
        t0, t1 = max(0.0, (-qb - r) / (2 * qa)), min(1.0, (-qb + r) / (2 * qa))
        if t0 > t1:
            return False
    lo, hi = centre[2] - length / 2, centre[2] + length / 2
    dz = b[2] - a[2]
    if abs(dz) < 1e-12:
        return lo <= a[2] <= hi
    za, zb = a[2] + t0 * dz, a[2] + t1 * dz
    return max(za, zb) >= lo and min(za, zb) <= hi


def sight_blocked(a, b, cylinders):
    """True if any of the cylinders (from load_cylinders) stands between a and b."""
    x0, x1 = min(a[0], b[0]), max(a[0], b[0])
    y0, y1 = min(a[1], b[1]), max(a[1], b[1])
    return any(x0 - r <= c[0] <= x1 + r and y0 - r <= c[1] <= y1 + r and segment_hits_cylinder(a, b, c, r, L)
               for c, r, L in cylinders)


BODY_COVER_HIDDEN = 0.5  # a figure counts as hidden when trunks or crowns cover more than this share of its body


def body_cover(cam, x, y, ground, cylinders, boxes=(), width=0.55, height=1.8, nw=4, nh=6):
    """Share of a figure's body hidden from the camera by the cylinders (and axis-aligned boxes, (name, centre, size)
    as load_boxes gives them): a nw x nh grid of points on an upright rectangle `width` wide and `height` tall, standing
    on the ground at (x, y) and turned to face the camera; each point is hidden if the line from the camera to it
    passes through a shape. Used by tools/truth_bridge.py and by make_world.py when it fits figure paths, so both
    call a figure hidden by the same rule."""
    dx, dy = x - cam[0], y - cam[1]
    d = math.hypot(dx, dy) or 1e-9
    px, py = -dy / d * width / 2, dx / d * width / 2   # half the body's width, across the line of sight
    reach = width / 2
    x0, x1 = min(cam[0], x) - reach, max(cam[0], x) + reach
    y0, y1 = min(cam[1], y) - reach, max(cam[1], y) + reach
    near = [(c, r, L) for c, r, L in cylinders if x0 - r <= c[0] <= x1 + r and y0 - r <= c[1] <= y1 + r]
    hidden = total = 0
    for i in range(nw):
        f = (i + 0.5) / nw * 2 - 1
        for j in range(nh):
            p = (x + f * px, y + f * py, ground + (j + 0.5) / nh * height)
            total += 1
            if any(segment_hits_cylinder(cam, p, c, r, L) for c, r, L in near) or \
                    any(segment_hits_box(cam, p, c, s) for _n, c, s in boxes):
                hidden += 1
    return hidden / total


def segment_hits_box(a, b, centre, size):
    """True if the segment a-b passes through the axis-aligned box (slab test)."""
    t0, t1 = 0.0, 1.0
    for k in range(3):
        lo, hi = centre[k] - size[k] / 2, centre[k] + size[k] / 2
        d = b[k] - a[k]
        if abs(d) < 1e-12:
            if a[k] < lo or a[k] > hi:
                return False
            continue
        ta, tb = (lo - a[k]) / d, (hi - a[k]) / d
        if ta > tb:
            ta, tb = tb, ta
        t0, t1 = max(t0, ta), min(t1, tb)
        if t0 > t1:
            return False
    return True


if __name__ == "__main__":
    actors = load_actors(sys.argv[1])
    for t in (float(v) for v in sys.argv[2:]):
        for name, traj in actors.items():
            x, y, z, yaw = traj.pose_at(t)
            uv = project((x, y, 1.3))  # torso height, drone on the ground at the origin
            pix = f"torso pixel ({uv[0]:.0f}, {uv[1]:.0f})" if uv else "behind camera"
            print(f"t={t:.2f} {name}: x={x:.2f} y={y:.2f} yaw={math.degrees(yaw):.0f} deg, {pix} if the drone sits at the origin")
