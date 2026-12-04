"""Phase 5 stand-in for the detector: the target's true position, projected into the drone's camera, sent to the node.

Runs in WSL beside the simulation (system python3, Gazebo bindings):
    GZ_PARTITION=px4sim python3 -I tools/truth_bridge.py [options]

Each time Gazebo publishes the world's poses it reads the drone's position and attitude, works out where the target
figure is from its scripted path at that simulation time (tools/actor_truth.py), projects the torso, head and feet
into the camera, and sends one UDP line to the node:
    <sim time s> <seen 0/1> <torso u px> <torso v px> <box height px>
"seen" is 0 when the torso is outside the image, behind the camera, hidden by a box in the world (unless
--no-occlusion), or inside a scheduled --hide window. Faults for the phase 5 tests: --hide, --noise, --jump.
"""
import argparse
import os
import random
import socket
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from actor_truth import load_actors, load_boxes, project_full, segment_hits_box, CAM_OFFSET  # noqa: E402

from gz.msgs10.pose_v_pb2 import Pose_V  # noqa: E402
from gz.transport13 import Node  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1280, 960
TORSO_Z, HEAD_Z, FEET_Z = 1.2, 1.75, 0.0


def windows(spec):
    out = []
    for item in filter(None, (s.strip() for s in (spec or "").split(","))):
        a, b = item.split(":")
        out.append((float(a), float(b)))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--world", default="shirt_lawn")
    ap.add_argument("--world-sdf", default=os.path.join(REPO, "sim", "gazebo", "worlds", "shirt_lawn.sdf"))
    ap.add_argument("--target", default="target_blue")
    ap.add_argument("--drone", default="x500_mono_cam_0")
    ap.add_argument("--port", type=int, default=15550)
    ap.add_argument("--rate", type=float, default=30.0, help="maximum send rate, Hz")
    ap.add_argument("--no-occlusion", action="store_true", help="ignore boxes in the world")
    ap.add_argument("--hide", default="", help="start:length,... in seconds after the bridge starts")
    ap.add_argument("--noise", type=float, default=0.0, help="Gaussian noise on the torso pixel, px (1 sigma)")
    ap.add_argument("--jump", default="", help="start:length,... windows where the torso is shifted by --jump-px")
    ap.add_argument("--jump-px", type=float, default=200.0)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    target = load_actors(args.world_sdf)[args.target]
    boxes = [] if args.no_occlusion else load_boxes(args.world_sdf)
    hides, jumps = windows(args.hide), windows(args.jump)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    dest = ("127.0.0.1", args.port)
    start = time.monotonic()
    last_send = [0.0]
    count = [0, 0]  # sent, seen
    lock = threading.Lock()

    def on_poses(msg):
        now = time.monotonic()
        if now - last_send[0] < 1.0 / args.rate:
            return
        drone = next((p for p in msg.pose if p.name == args.drone), None)
        if drone is None:
            return
        t = msg.header.stamp.sec + msg.header.stamp.nsec * 1e-9
        pos = (drone.position.x, drone.position.y, drone.position.z)
        q = (drone.orientation.w, drone.orientation.x, drone.orientation.y, drone.orientation.z)
        x, y, _z, _yaw = target.pose_at(t)
        torso = project_full((x, y, TORSO_Z), pos, q)
        head = project_full((x, y, HEAD_Z), pos, q)
        feet = project_full((x, y, FEET_Z), pos, q)
        seen = torso is not None and 0 <= torso[0] < W and 0 <= torso[1] < H
        if seen and boxes:
            cam = (pos[0] + CAM_OFFSET[0], pos[1] + CAM_OFFSET[1], pos[2] + CAM_OFFSET[2])  # small-angle: offset in world
            seen = not any(segment_hits_box(cam, (x, y, TORSO_Z), c, s) for _n, c, s in boxes)
        el = now - start
        if any(a <= el < a + b for a, b in hides):
            seen = False
        u, v, h = (torso[0], torso[1], (feet[1] - head[1]) if (feet and head) else 0.0) if torso else (-1.0, -1.0, 0.0)
        if seen and args.noise > 0:
            u += random.gauss(0, args.noise)
            v += random.gauss(0, args.noise)
        if seen and any(a <= el < a + b for a, b in jumps):
            u += args.jump_px
        sock.sendto(f"{t:.3f} {int(seen)} {u:.1f} {v:.1f} {h:.1f}\n".encode(), dest)
        with lock:
            last_send[0] = now
            count[0] += 1
            count[1] += int(seen)

    node = Node()
    topic = f"/world/{args.world}/pose/info"
    if not node.subscribe(Pose_V, topic, on_poses):
        sys.exit(f"subscribe failed: {topic}")
    print(f"truth bridge: {topic} -> udp {dest[0]}:{dest[1]}, occlusion {'off' if args.no_occlusion else 'on'}, "
          f"hide {hides}, noise {args.noise} px, jump {jumps}", flush=True)
    try:
        while True:
            time.sleep(5.0)
            if not args.quiet:
                with lock:
                    print(f"[{time.monotonic() - start:7.1f} s] sent {count[0]}, seen {count[1]}", flush=True)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
