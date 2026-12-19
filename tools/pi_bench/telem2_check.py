"""TELEM2 link check on the Pi, standard library only.
1. Listen on /dev/serial0 for 5 s: bytes, MAVLink frames, message ids and system ids (Pixhawk TX -> Pi RX).
2. Ask for one parameter (PARAM_REQUEST_READ MAV_1_CONFIG) and a message (COMMAND_LONG REQUEST_MESSAGE
   AUTOPILOT_VERSION); count the answers (Pi TX -> Pixhawk RX)."""
import os, struct, sys, termios, time, collections

DEV = sys.argv[1] if len(sys.argv) > 1 else "/dev/serial0"
BAUD = {921600: termios.B921600, 57600: termios.B57600, 115200: termios.B115200}[int(sys.argv[2]) if len(sys.argv) > 2 else 921600]

fd = os.open(DEV, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
a = termios.tcgetattr(fd)
a[0] = 0; a[1] = 0; a[2] = termios.CS8 | termios.CREAD | termios.CLOCAL; a[3] = 0
a[4] = a[5] = BAUD
termios.tcsetattr(fd, termios.TCSANOW, a)
termios.tcflush(fd, termios.TCIOFLUSH)


def crc(data, c=0xFFFF):
    for b in data:
        t = b ^ (c & 0xFF)
        t = (t ^ (t << 4)) & 0xFF
        c = ((c >> 8) ^ (t << 8) ^ (t << 3) ^ (t >> 4)) & 0xFFFF
    return c


CRC_EXTRA = {0: 50, 22: 220, 77: 143, 148: 178}
seq = 0
SYS, COMP = 245, 190


def send(msgid, payload, extra):
    global seq
    hdr = struct.pack("<BBBBBBBHB", 0xFD, len(payload), 0, 0, seq & 0xFF, SYS, COMP, msgid & 0xFFFF, msgid >> 16)
    seq += 1
    c = crc(hdr[1:] + payload + bytes([extra]))
    os.write(fd, hdr + payload + struct.pack("<H", c))


buf = bytearray()
stats = collections.Counter()
sysids = collections.Counter()
good = bad = nbytes = 0
seen = {}


def pump(seconds):
    global buf, good, bad, nbytes
    end = time.time() + seconds
    while time.time() < end:
        try:
            d = os.read(fd, 4096)
        except BlockingIOError:
            d = b""
        if not d:
            time.sleep(0.005)
            continue
        nbytes += len(d)
        buf += d
        while True:
            i = buf.find(b"\xfd")
            if i < 0:
                buf.clear(); break
            if i:
                del buf[:i]
            if len(buf) < 12:
                break
            ln = buf[1]
            flags = buf[2]
            total = 12 + ln + (13 if flags & 1 else 0)
            if len(buf) < total:
                break
            msgid = buf[7] | buf[8] << 8 | buf[9] << 16
            payload = bytes(buf[10:10 + ln])
            ok = None
            if msgid in CRC_EXTRA:
                ok = crc(bytes(buf[1:10]) + payload + bytes([CRC_EXTRA[msgid]])) == struct.unpack_from("<H", buf, 10 + ln)[0]
                if not ok:
                    del buf[:1]; bad += 1; continue
            good += 1
            stats[msgid] += 1
            sysids[(buf[5], buf[6])] += 1
            seen.setdefault(msgid, payload)
            del buf[:total]


t0 = time.time()
pump(5.0)
print(f"listen 5 s: {nbytes} bytes ({nbytes/5:.0f} B/s), {good} frames, crc-checked bad {bad}")
print("  from (sys,comp), 20 or more frames:", {k: v for k, v in sysids.items() if v >= 20})
print("  top message ids:", stats.most_common(12))
if 0 in seen:
    p = seen[0]
    ctype, ap, base, custom, status, ver = p[4], p[5], p[6], struct.unpack_from("<I", p, 0)[0], p[7], p[8]
    print(f"  HEARTBEAT: type {ctype}, autopilot {ap} (12 = PX4), base_mode {base}, system_status {status}")

# ---- direction 2: ask, then read answers ----
before22, before77, before148 = stats[22], stats[77], stats[148]
pid = b"MAV_1_CONFIG".ljust(16, b"\0")
for k in range(3):
    send(0, struct.pack("<IBBBBB", 0, 18, 8, 0, 4, 3), 50)                      # HEARTBEAT: onboard controller
    send(20, struct.pack("<hBB16s", -1, 1, 1, pid), 214)                       # PARAM_REQUEST_READ
    send(76, struct.pack("<7fHBBB", 148, 0, 0, 0, 0, 0, 0, 512, 1, 1, k), 152)  # COMMAND_LONG REQUEST_MESSAGE 148
    pump(1.0)
pump(2.0)
print(f"answers after the requests: PARAM_VALUE {stats[22]-before22}, COMMAND_ACK {stats[77]-before77}, AUTOPILOT_VERSION {stats[148]-before148}")
if stats[22] > before22:
    p = seen.get(22)
if 22 in seen:
    v, cnt, idx = struct.unpack_from("<fHH", seen[22], 0)
    name = seen[22][8:24].split(b"\0")[0].decode(errors="replace")
    ptype = seen[22][24] if len(seen[22]) > 24 else None
    if ptype in (6, 5, 4, 3, 2, 1):
        iv = struct.unpack_from("<i", seen[22], 0)[0]
        print(f"  PARAM_VALUE {name} = {iv} (int)")
    else:
        print(f"  PARAM_VALUE {name} = {v}")
if 148 in seen:
    caps, uid = struct.unpack_from("<QQ", seen[148], 0)
    fw = struct.unpack_from("<I", seen[148], 16)[0]
    print(f"  AUTOPILOT_VERSION flight_sw 0x{fw:08x} -> {fw>>24}.{(fw>>16)&255}.{(fw>>8)&255}")
os.close(fd)
