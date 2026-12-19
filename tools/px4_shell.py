"""On the PC: read the TELEM2 parameters and run commands in PX4's MAVLink shell over the Pixhawk's USB.
Needs Windows Python with pymavlink and pyserial, and the port free (QGroundControl closed, tools/mav_relay.py stopped).
usage: python tools/px4_shell.py COM3 "mavlink status" ["uorb top -1" ...]"""
import sys, time
from pymavlink import mavutil

port = sys.argv[1]
cmds = sys.argv[2:]
m = mavutil.mavlink_connection(port, baud=115200, source_system=255, source_component=190)
hb = m.wait_heartbeat(timeout=10)
print("heartbeat from", m.target_system, m.target_component, "autopilot", hb.autopilot if hb else None)

for name in ("MAV_1_CONFIG", "MAV_1_MODE", "MAV_1_FLOW_CTRL", "MAV_1_FORWARD", "MAV_1_RATE", "SER_TEL2_BAUD", "MAV_PROTO_VER", "MAV_SYS_ID"):
    m.mav.param_request_read_send(m.target_system, m.target_component, name.encode(), -1)
    t = time.time() + 2
    while time.time() < t:
        p = m.recv_match(type="PARAM_VALUE", blocking=True, timeout=0.5)
        if p and p.param_id == name:
            v = p.param_value
            if p.param_type in (1, 2, 3, 4, 5, 6):
                import struct
                v = struct.unpack("<i", struct.pack("<f", p.param_value))[0]
            print(f"  {name} = {v}")
            break
    else:
        print(f"  {name}: no answer")

DEV_SHELL = 10
FLAGS = mavutil.mavlink.SERIAL_CONTROL_FLAG_RESPOND | mavutil.mavlink.SERIAL_CONTROL_FLAG_EXCLUSIVE


def shell_write(text):
    b = text.encode()
    while b:
        chunk, b = b[:70], b[70:]
        data = list(chunk) + [0] * (70 - len(chunk))
        m.mav.serial_control_send(DEV_SHELL, FLAGS, 0, 0, len(chunk), data)


def shell_read(seconds):
    out = []
    end = time.time() + seconds
    while time.time() < end:
        msg = m.recv_match(type="SERIAL_CONTROL", blocking=True, timeout=0.2)
        if msg is None:
            m.mav.serial_control_send(DEV_SHELL, FLAGS, 0, 0, 0, [0] * 70)
            continue
        out.append(bytes(msg.data[: msg.count]).decode(errors="replace"))
    return "".join(out)


shell_write("\n")
shell_read(1.0)
for c in cmds:
    shell_write(c + "\n")
    print(f"----- {c}")
    print(shell_read(3.0))
m.mav.serial_control_send(DEV_SHELL, 0, 0, 0, 0, [0] * 70)
