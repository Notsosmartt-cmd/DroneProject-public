#!/usr/bin/env python3
"""Fly the patched SITL through the GPS error switch modes and record events.

Runs in WSL while the patched PX4 (PX4_DIR=~/PX4-gpsnoise) is up. Acts as the ground station (heartbeats on the
GCS link, UDP 14550), arms and takes off with PX4's shell commands, changes SIM_GPS_ZONE with `param set`, moves the
drone with MAV_CMD_DO_REPOSITION for the zone-map leg, then lands and puts SIM_GPS_ZONE back to 0.
"""
import json
import math
import os
import subprocess
import sys
import threading
import time

from pymavlink import mavutil

BIN = os.path.expanduser("~/PX4-gpsnoise/build/px4_sitl_default/bin")
OUT = sys.argv[1]
EVENTS = []
R_EARTH = 6371000.0


def log(kind, **kw):
    rec = {"wall": time.time(), "kind": kind, **kw}
    EVENTS.append(rec)
    print(json.dumps(rec), flush=True)


def sh(*args, timeout=20):
    try:
        r = subprocess.run([os.path.join(BIN, args[0])] + list(args[1:]), capture_output=True, text=True,
                           timeout=timeout)
        return (r.stdout + r.stderr).strip()
    except subprocess.TimeoutExpired:
        return "timeout"


def status(tag):
    txt = sh("px4-gz_bridge", "status")
    lines = [l for l in txt.splitlines() if "GPS error switch" in l or "zone now" in l]
    gps = sh("px4-listener", "sensor_gps", "-n", "1")
    keep = [l.strip() for l in gps.splitlines() if any(k in l for k in ("eph:", "epv:", "satellites_used", "fix_type",
                                                                         "latitude_deg", "longitude_deg"))]
    log("status", tag=tag, bridge=lines, sensor_gps=keep)


def set_zone(v, **extra):
    for k, val in extra.items():
        log("param", name=k, value=val, out=sh("px4-param", "set", k, str(val)))
    log("param", name="SIM_GPS_ZONE", value=v, out=sh("px4-param", "set", "SIM_GPS_ZONE", str(v)))


def hold(seconds, tag):
    t_end = time.time() + seconds
    n = 0
    while time.time() < t_end:
        time.sleep(min(15, max(0.1, t_end - time.time())))
        n += 1
        status(f"{tag}#{n}")


def main():
    m = mavutil.mavlink_connection("udpin:0.0.0.0:14550", source_system=255, source_component=190)
    m.wait_heartbeat(timeout=60)
    log("heartbeat", sys=m.target_system)
    stop = threading.Event()

    def hb():
        while not stop.is_set():
            m.mav.heartbeat_send(mavutil.mavlink.MAV_TYPE_GCS, mavutil.mavlink.MAV_AUTOPILOT_INVALID, 0, 0, 0)
            time.sleep(1)

    threading.Thread(target=hb, daemon=True).start()

    # home for the reposition legs
    home = None
    m.mav.command_long_send(m.target_system, m.target_component, mavutil.mavlink.MAV_CMD_REQUEST_MESSAGE, 0,
                            242, 0, 0, 0, 0, 0, 0)
    t0 = time.time()
    while time.time() - t0 < 20 and home is None:
        msg = m.recv_match(type="HOME_POSITION", blocking=True, timeout=2)
        if msg:
            home = (msg.latitude * 1e-7, msg.longitude * 1e-7, msg.altitude * 1e-3)
    log("home", home=home)

    def reposition(east, north, alt_rel):
        lat = home[0] + math.degrees(north / R_EARTH)
        lon = home[1] + math.degrees(east / (R_EARTH * math.cos(math.radians(home[0]))))
        m.mav.command_int_send(m.target_system, m.target_component, mavutil.mavlink.MAV_FRAME_GLOBAL_RELATIVE_ALT_INT,
                               mavutil.mavlink.MAV_CMD_DO_REPOSITION, 0, 0, -1, 1, 0, float("nan"),
                               int(lat * 1e7), int(lon * 1e7), alt_rel)
        ack = m.recv_match(type="COMMAND_ACK", blocking=True, timeout=5)
        log("reposition", east=east, north=north, alt=alt_rel, ack=(ack.result if ack else None))

    set_zone(0)
    hold(30, "ground_stock")
    log("arm", out=sh("px4-commander", "arm"))
    time.sleep(2)
    log("takeoff", out=sh("px4-commander", "takeoff"))
    hold(30, "climb")

    hold(60, "hover_stock")
    set_zone(1)
    hold(150, "open")
    set_zone(2)
    hold(120, "edge")
    set_zone(4, SIM_GPS_ERR_H=2.0, SIM_GPS_ERR_V=3.0, SIM_GPS_ERR_TAU=5.0, SIM_GPS_EPH=2.5, SIM_GPS_EPV=4.0,
             SIM_GPS_USED=7)
    hold(90, "custom")
    log("param", name="SIM_GPS_USED", value=10, out=sh("px4-param", "set", "SIM_GPS_USED", "10"))
    set_zone(6)
    hold(75, "trace")
    set_zone(5)
    hold(20, "map_home")
    reposition(10, 0, 10)
    hold(45, "map_east10")
    reposition(25, 0, 10)
    hold(45, "map_east25")
    reposition(0, 0, 10)
    hold(45, "map_back")
    set_zone(3)
    hold(150, "trees")
    set_zone(0)
    hold(60, "hover_stock_end")
    log("land", out=sh("px4-commander", "land"))
    hold(40, "landing")
    log("disarm", out=sh("px4-commander", "disarm"))
    set_zone(0)
    stop.set()
    with open(os.path.join(OUT, "events.json"), "w") as f:
        json.dump(EVENTS, f, indent=1)


if __name__ == "__main__":
    try:
        main()
    finally:
        with open(os.path.join(OUT, "events.json"), "w") as f:
            json.dump(EVENTS, f, indent=1)
