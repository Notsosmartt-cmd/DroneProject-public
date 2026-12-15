"""Ground-flow test 6, first step (problem F9): PX4 flown on a vision velocity alone, before the estimator is in the node.

Runs in WSL beside the simulation (system python3 with the Gazebo bindings and pymavlink):
    GZ_PARTITION=px4sim python3 -I tools/ground_flow/ev_velocity_bridge.py <world> [--rate 10] [--noise 0.03]
        [--bias 0.0] [--drop 0.0] [--delay 0.0] [--port 14580] [--log out.csv]

Reads the drone's true pose from Gazebo (/world/<world>/pose/info), differences it into a velocity, adds what the
ground-flow estimator measured in tests 2-5 (Gaussian noise --noise m/s per axis, a scale error --bias as a share, a share
--drop of estimates missing, a --delay in seconds), turns it into the body's forward-right-down axes and sends it to PX4
as MAVLink ODOMETRY (velocity only, position and attitude NaN) at --rate a second, with its variance. PX4 fuses it when
EKF2_EV_CTRL has bit 2 (3D velocity); with EKF2_GPS_CTRL = 0 the GPS is not fused. This stands in for the real
estimator (tools/ground_flow/gazebo_test2.py), to learn whether PX4 can hover and follow on a velocity alone.
"""
import argparse
import math
import random
import signal
import sys
import threading
import time
from collections import deque

import site  # noqa: E402
sys.path.append(site.getusersitepackages())   # pymavlink is installed for the user; python3 -I leaves that folder out

from gz.msgs10.pose_v_pb2 import Pose_V  # noqa: E402
from gz.transport13 import Node  # noqa: E402
import os  # noqa: E402
os.environ["MAVLINK20"] = "1"                 # ODOMETRY is a MAVLink 2 message of the common set
from pymavlink import mavutil  # noqa: E402
mavutil.set_dialect("common")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("world")
    ap.add_argument("--drone", default="x500_mono_cam_0")
    ap.add_argument("--rate", type=float, default=10.0)
    ap.add_argument("--noise", type=float, default=0.03)
    ap.add_argument("--bias", type=float, default=0.0)
    ap.add_argument("--drop", type=float, default=0.0)
    ap.add_argument("--delay", type=float, default=0.0)
    ap.add_argument("--port", type=int, default=18570, help="PX4's ground-station MAVLink port: 14580 is the node's, and PX4 locks a link onto its first sender")
    ap.add_argument("--window", type=float, default=0.1, help="seconds the velocity is differenced over")
    ap.add_argument("--log")
    a = ap.parse_args()
    hist = deque(maxlen=400)                      # (sim t, x, y, z, qw, qx, qy, qz)
    lock = threading.Lock()

    def on_poses(msg):
        d = next((p for p in msg.pose if p.name == a.drone), None)
        if d is None:
            return
        t = msg.header.stamp.sec + msg.header.stamp.nsec * 1e-9
        with lock:
            hist.append((t, d.position.x, d.position.y, d.position.z, d.orientation.w, d.orientation.x,
                         d.orientation.y, d.orientation.z))

    node = Node()
    if not node.subscribe(Pose_V, f"/world/{a.world}/pose/info", on_poses):
        sys.exit("subscribe failed")
    mav = mavutil.mavlink_connection(f"udpout:127.0.0.1:{a.port}", source_system=1, source_component=197)
    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    log = open(a.log, "w") if a.log else None
    if log:
        log.write("sim_s,vx_true,vy_true,vz_true,vf_sent,vr_sent,vd_sent,sent\n")
    rng = random.Random(5)
    print(f"ev bridge: {a.world}, {a.rate}/s, noise {a.noise} m/s, bias {a.bias}, drop {a.drop}, delay {a.delay} s", flush=True)
    boot = time.time()
    while not stop.is_set():
        time.sleep(1.0 / a.rate)
        with lock:
            if len(hist) < 10:
                continue
            now = hist[-1][0]
            want = now - a.delay
            later = next((h for h in reversed(hist) if h[0] <= want), None)
            earlier = next((h for h in reversed(hist) if h[0] <= want - a.window), None)
        if later is None or earlier is None or later[0] - earlier[0] < 0.5 * a.window:
            continue
        dt = later[0] - earlier[0]
        vx, vy, vz = ((later[i] - earlier[i]) / dt for i in (1, 2, 3))       # world ENU
        qw, qx, qy, qz = later[4:8]
        yaw = math.atan2(2 * (qw * qz + qx * qy), 1 - 2 * (qy * qy + qz * qz))
        # world ENU -> body forward/left (yaw only; PX4 rotates body FRD with its own attitude, the tilt is small)
        vf = math.cos(yaw) * vx + math.sin(yaw) * vy
        vl = -math.sin(yaw) * vx + math.cos(yaw) * vy
        s = 1.0 + a.bias
        vf, vr, vd = (s * vf + rng.gauss(0, a.noise), s * -vl + rng.gauss(0, a.noise), s * -vz + rng.gauss(0, a.noise))
        sent = rng.random() >= a.drop
        if sent:
            nan = float("nan")
            var = max(a.noise, 0.02) ** 2
            cov = [nan] * 21                    # upper triangle of vx, vy, vz, roll, pitch, yaw rates, row by row
            for i in (0, 6, 11):
                cov[i] = var
            for i in (1, 2, 7):
                cov[i] = 0.0
            mav.mav.odometry_send(int((time.time() - boot) * 1e6), mavutil.mavlink.MAV_FRAME_LOCAL_FRD,
                                  mavutil.mavlink.MAV_FRAME_BODY_FRD, nan, nan, nan, [nan, nan, nan, nan],
                                  vf, vr, vd, nan, nan, nan, [nan] * 21, cov, 0, mavutil.mavlink.MAV_ESTIMATOR_TYPE_VIO, 50)
        if log:
            log.write(f"{later[0]:.3f},{vx:.3f},{vy:.3f},{vz:.3f},{vf:.3f},{vr:.3f},{vd:.3f},{int(sent)}\n")
    if log:
        log.close()


if __name__ == "__main__":
    main()
