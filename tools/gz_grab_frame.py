"""Save one Gazebo camera frame as a binary PPM (runs in WSL with the system python3).

Usage: python3 -I tools/gz_grab_frame.py <image topic> <out.ppm>
Set GZ_PARTITION to the same value the simulation was started with.
Uses the Gazebo Harmonic Python bindings (gz.transport13, gz.msgs10) installed with Gazebo.
"""
import sys
import threading

from gz.msgs10.image_pb2 import Image
from gz.transport13 import Node

topic, out = sys.argv[1], sys.argv[2]
got = threading.Event()


def on_image(msg):
    if got.is_set():
        return
    with open(out, "wb") as f:
        f.write(b"P6\n%d %d\n255\n" % (msg.width, msg.height))
        f.write(msg.data)
    print(f"saved {msg.width}x{msg.height} sim t={msg.header.stamp.sec}.{msg.header.stamp.nsec:09d}")
    got.set()


node = Node()
if not node.subscribe(Image, topic, on_image):
    sys.exit("subscribe failed")
if not got.wait(20):
    sys.exit("no frame in 20 s")
