"""Print the true positions of named Gazebo entities (walking figures, the drone) from the world's pose topic.

Runs in WSL with the system python3 and the Gazebo Harmonic bindings:
    GZ_PARTITION=px4sim python3 -I tools/gz_poses.py [world] [seconds] [names...]
Defaults: world shirt_lawn, 10 s, names target_blue crosser_green x500_mono_cam_0.
Prints one line per second: sim time, then x y z (metres, world frame) and yaw (degrees) per entity.
"""
import math
import sys
import threading
import time

from gz.msgs10.pose_v_pb2 import Pose_V
from gz.transport13 import Node

world = sys.argv[1] if len(sys.argv) > 1 else "shirt_lawn"
seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 10.0
names = sys.argv[3:] or ["target_blue", "crosser_green", "x500_mono_cam_0"]

latest = {}
stamp = [0.0]
lock = threading.Lock()


def yaw_deg(q):
    return math.degrees(math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z)))


def on_poses(msg):
    with lock:
        stamp[0] = msg.header.stamp.sec + msg.header.stamp.nsec * 1e-9
        for p in msg.pose:
            if p.name in names:
                latest[p.name] = (p.position.x, p.position.y, p.position.z, yaw_deg(p.orientation))


node = Node()
topic = f"/world/{world}/pose/info"
if not node.subscribe(Pose_V, topic, on_poses):
    sys.exit(f"subscribe failed: {topic}")
end = time.time() + seconds
while time.time() < end:
    time.sleep(1.0)
    with lock:
        parts = [f"t={stamp[0]:7.2f}"]
        for n in names:
            if n in latest:
                x, y, z, yaw = latest[n]
                parts.append(f"{n} {x:6.2f} {y:6.2f} {z:5.2f} {yaw:7.1f}")
            else:
                parts.append(f"{n} (not seen)")
    print(" | ".join(parts), flush=True)
