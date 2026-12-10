"""Two-way MAVLink relay on the PC: the Pixhawk's USB serial port <-> UDP to QGroundControl and to the Pi.

    python -I tools/mav_relay.py [--port COM3] [--pi 192.168.50.2:14540] [--qgc 127.0.0.1:14550] [--bind 14560] [--also host:port]

Written 2026-12-08 for SIM_PLAN phase 9, so the node on the Pi can reach the real Pixhawk while the Pixhawk stays on
the PC's USB (no serial lead to TELEM2 yet). QGroundControl's own MAVLink forwarding only passes the vehicle's messages
out; nothing sent back reaches the vehicle (tried 2026-12-08), hence this relay.

- Standard library only (no pyserial): the COM port is opened as a file and its read timeouts set through ctypes.
- QGroundControl must not hold the port itself: switch off its USB auto-connect for Pixhawk and leave UDP auto-connect
  on; it then finds the vehicle on UDP 14550 as it does for the simulation.
- Everything read from the Pixhawk is cut into whole MAVLink frames and sent to both the Pi and QGroundControl.
  Every datagram received from either is written to the Pixhawk unchanged.
- Prints a line of counts every 10 s. Stop with Ctrl-C.
"""
import argparse
import ctypes
import msvcrt
import socket
import sys
import threading
import time
from ctypes import wintypes

ap = argparse.ArgumentParser()
ap.add_argument("--port", default="COM3")
ap.add_argument("--pi", default="192.168.50.2:14540")
ap.add_argument("--qgc", default="127.0.0.1:14550")
ap.add_argument("--bind", type=int, default=14560, help="local UDP port the relay sends from and listens on")
ap.add_argument("--also", action="append", default=[], help="more host:port targets that get the Pixhawk's messages (a logger)")
args = ap.parse_args()


def addr(text):
    host, port = text.rsplit(":", 1)
    return host, int(port)


class COMMTIMEOUTS(ctypes.Structure):
    _fields_ = [("ReadIntervalTimeout", wintypes.DWORD), ("ReadTotalTimeoutMultiplier", wintypes.DWORD),
                ("ReadTotalTimeoutConstant", wintypes.DWORD), ("WriteTotalTimeoutMultiplier", wintypes.DWORD),
                ("WriteTotalTimeoutConstant", wintypes.DWORD)]


try:
    ser = open(r"\\.\%s" % args.port, "r+b", buffering=0)
except OSError as e:
    sys.exit(f"cannot open {args.port}: {e}. Is QGroundControl still connected to it over USB?")
handle = msvcrt.get_osfhandle(ser.fileno())
# return whatever has arrived, waiting at most 50 ms when nothing has
t = COMMTIMEOUTS(0xFFFFFFFF, 0xFFFFFFFF, 50, 0, 1000)
if not ctypes.windll.kernel32.SetCommTimeouts(wintypes.HANDLE(handle), ctypes.byref(t)):
    sys.exit("SetCommTimeouts failed")

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", args.bind))
targets = [addr(args.pi), addr(args.qgc)] + [addr(a) for a in args.also]
stats = {"frames_out": 0, "bytes_out": 0, "dgrams_in": 0, "bytes_in": 0, "junk": 0}
peers = {}
lock = threading.Lock()
stop = threading.Event()


def frames(buf):
    """Cut whole MAVLink 1 and 2 frames off the front of buf; return (frames, rest, junk bytes skipped)."""
    out, i, junk = [], 0, 0
    while i < len(buf):
        b = buf[i]
        if b == 0xFE:
            if i + 2 > len(buf):
                break
            n = 8 + buf[i + 1]
        elif b == 0xFD:
            if i + 3 > len(buf):
                break
            n = 12 + buf[i + 1] + (13 if buf[i + 2] & 0x01 else 0)
        else:
            i += 1
            junk += 1
            continue
        if i + n > len(buf):
            break
        out.append(bytes(buf[i:i + n]))
        i += n
    return out, buf[i:], junk


def from_pixhawk():
    buf = bytearray()
    while not stop.is_set():
        data = ser.read(4096)
        if not data:
            continue
        buf += data
        out, rest, junk = frames(buf)
        buf = bytearray(rest)
        for f in out:
            for tgt in targets:
                try:
                    sock.sendto(f, tgt)
                except OSError:
                    pass
        with lock:
            stats["frames_out"] += len(out)
            stats["bytes_out"] += sum(map(len, out))
            stats["junk"] += junk


def to_pixhawk():
    sock.settimeout(0.5)
    while not stop.is_set():
        try:
            data, peer = sock.recvfrom(65535)
        except socket.timeout:
            continue
        except OSError:
            continue
        ser.write(data)
        with lock:
            stats["dgrams_in"] += 1
            stats["bytes_in"] += len(data)
            peers[peer[0]] = peers.get(peer[0], 0) + 1


threading.Thread(target=from_pixhawk, daemon=True).start()
threading.Thread(target=to_pixhawk, daemon=True).start()
print(f"relay: {args.port} <-> UDP {args.bind}, sending to {targets}", flush=True)
try:
    while True:
        time.sleep(10)
        with lock:
            print(time.strftime("%H:%M:%S"), dict(stats), "from:", dict(peers), flush=True)
except KeyboardInterrupt:
    stop.set()
