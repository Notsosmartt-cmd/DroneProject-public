"""Measure how fast a running simulation goes: real-time factor and the drone camera's frame rate.

Runs in WSL with the system python3 and the Gazebo Harmonic bindings:
    GZ_PARTITION=px4sim python3 -I tools/gz_rate.py <world> [seconds] [camera model]
Defaults: 30 s, camera model x500_mono_cam_0.
Prints one line: simulated seconds per real second over the window (from the world's stats topic, timed on arrival),
the lowest real-time factor Gazebo itself reported in the window, and the camera frames received per simulated
second and per real second.
"""
import sys
import threading
import time

from gz.msgs10.image_pb2 import Image
from gz.msgs10.world_stats_pb2 import WorldStatistics
from gz.transport13 import Node

world = sys.argv[1]
seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 30.0
model = sys.argv[3] if len(sys.argv) > 3 else "x500_mono_cam_0"
lock = threading.Lock()
stats, frames = [], []          # (arrival, sim time, reported factor); (arrival, stamp)


def on_stats(msg):
    with lock:
        stats.append((time.monotonic(), msg.sim_time.sec + msg.sim_time.nsec * 1e-9, msg.real_time_factor))


def on_image(msg):
    with lock:
        frames.append((time.monotonic(), msg.header.stamp.sec + msg.header.stamp.nsec * 1e-9))


node = Node()
image_topic = f"/world/{world}/model/{model}/link/camera_link/sensor/camera/image"
if not node.subscribe(WorldStatistics, f"/world/{world}/stats", on_stats) or not node.subscribe(Image, image_topic, on_image):
    sys.exit("subscribe failed")
time.sleep(seconds)
with lock:
    s, f = list(stats), list(frames)
if len(s) < 2:
    sys.exit(f"no stats on /world/{world}/stats in {seconds:.0f} s (is GZ_PARTITION set?)")
wall, sim = s[-1][0] - s[0][0], s[-1][1] - s[0][1]
line = f"{world}: real-time factor {sim / wall:.3f} over {wall:.1f} s (lowest reported {min(x[2] for x in s):.3f})"
if len(f) >= 2:
    line += (f"; camera {len(f)} frames, {(len(f) - 1) / (f[-1][1] - f[0][1]):.1f} per simulated second, "
             f"{(len(f) - 1) / (f[-1][0] - f[0][0]):.1f} per real second")
else:
    line += f"; camera: {len(f)} frames on {image_topic}"
print(line)
