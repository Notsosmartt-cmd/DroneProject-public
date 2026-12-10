"""Log PX4's mode, arming and text messages with times, from a MAVLink UDP stream (runs on the Pi with pymavlink).

    ~/venvs/mavproxy/bin/python mav_watch.py [port] [seconds] > watch.txt

Written 2026-12-08 for the SIM_PLAN phase 9 kill test: tools/mav_relay.py --also 192.168.50.2:14541 copies the
Pixhawk's messages here, so the mode change after the node is killed can be timed without sharing the node's port.
Prints one line per change of armed state or flight mode, every STATUSTEXT, and the last OFFBOARD setpoint time seen.
"""
import sys
import time

from pymavlink import mavutil

port = int(sys.argv[1]) if len(sys.argv) > 1 else 14541
seconds = float(sys.argv[2]) if len(sys.argv) > 2 else 300
m = mavutil.mavlink_connection(f"udpin:0.0.0.0:{port}", source_system=1, source_component=198)
t0, last = time.time(), None
print(f"watching UDP {port} for {seconds:.0f} s; times are wall-clock", flush=True)
while time.time() - t0 < seconds:
    msg = m.recv_match(type=["HEARTBEAT", "STATUSTEXT"], blocking=True, timeout=1)
    if msg is None:
        continue
    now = time.strftime("%H:%M:%S") + f".{int((time.time() % 1) * 1000):03d}"
    if msg.get_type() == "HEARTBEAT":
        if msg.get_srcSystem() != 1 or msg.get_srcComponent() != 1:
            continue
        state = (bool(msg.base_mode & 128), mavutil.mode_string_v10(msg))
        if state != last:
            print(f"{now}  armed={state[0]}  mode={state[1]}", flush=True)
            last = state
    else:
        print(f"{now}  text: {msg.text}", flush=True)
