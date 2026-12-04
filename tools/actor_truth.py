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


def load_actors(world_sdf):
    actors = {}
    for actor in ET.parse(world_sdf).getroot().iter("actor"):
        script = actor.find("script")
        loop = (script.findtext("loop") or "true").strip() == "true"
        delay = float(script.findtext("delay_start") or 0.0)
        wps = []
        for wp in script.find("trajectory").iter("waypoint"):
            x, y, z, _r, _p, yaw = (float(v) for v in wp.findtext("pose").split())
            wps.append((float(wp.findtext("time")), (x, y, z, yaw)))
        actors[actor.get("name")] = Trajectory(actor.get("name"), wps, loop, delay)
    return actors


# x500_mono_cam camera (PX4 v1.18.0): 0.12 m forward, 0.03 m left, 0.242 m up from base_link, looking along +x;
# 1280 x 960, fx = fy = 539.94 px, centre (640, 480) (camera_info, phase 1).
CAM_OFFSET = (0.12, 0.03, 0.242)
FX, CX, CY = 539.94, 640.0, 480.0


def project(point, drone_xyz=(0.0, 0.0, 0.0), drone_yaw=0.0):
    """Pixel (u, v) of a world point seen by the forward camera of a level drone, or None if behind it."""
    c, s = math.cos(drone_yaw), math.sin(drone_yaw)
    cam = (drone_xyz[0] + c * CAM_OFFSET[0] - s * CAM_OFFSET[1],
           drone_xyz[1] + s * CAM_OFFSET[0] + c * CAM_OFFSET[1],
           drone_xyz[2] + CAM_OFFSET[2])
    dx, dy, dz = (point[k] - cam[k] for k in range(3))
    fwd, left = c * dx + s * dy, -s * dx + c * dy
    if fwd <= 0.1:
        return None
    return CX - FX * left / fwd, CY - FX * dz / fwd


def project_full(point, drone_xyz, drone_quat):
    """Pixel (u, v) of a world point for the forward camera of a drone in any attitude, and its forward
    distance in metres, or None if behind the camera. drone_quat is (w, x, y, z), Gazebo world frame
    (x forward at spawn, y left, z up); the camera is fixed to the body, looking along body +x."""
    w, x, y, z = drone_quat
    # rotation matrix body -> world
    r = ((1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)),
         (2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)),
         (2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)))
    d = [point[k] - drone_xyz[k] for k in range(3)]
    body = [sum(r[i][k] * d[i] for i in range(3)) for k in range(3)]  # world -> body: R^T d
    fwd, left, up = (body[k] - CAM_OFFSET[k] for k in range(3))
    if fwd <= 0.1:
        return None
    return CX - FX * left / fwd, CY - FX * up / fwd, fwd


def load_boxes(world_sdf):
    """Axis-aligned static boxes in the world (name, centre, size), for line-of-sight checks."""
    boxes = []
    for model in ET.parse(world_sdf).getroot().iter("model"):
        size = model.find("./link/collision/geometry/box/size")
        pose = model.findtext("pose")
        if size is None or pose is None:
            continue
        c = [float(v) for v in pose.split()[:3]]
        s = [float(v) for v in size.text.split()]
        boxes.append((model.get("name"), c, s))
    return boxes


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
