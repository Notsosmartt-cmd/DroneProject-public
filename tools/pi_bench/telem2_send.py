"""On the Pi: send MAVLink heartbeats (5 a second) and a parameter request (once a second) on /dev/serial0 for N seconds,
reading (and discarding) what arrives so the receive buffer never fills."""
import os, struct, sys, termios, time

DEV, BAUD, SECS = "/dev/serial0", termios.B921600, float(sys.argv[1]) if len(sys.argv) > 1 else 25
fd = os.open(DEV, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
a = termios.tcgetattr(fd)
a[0] = 0; a[1] = 0; a[2] = termios.CS8 | termios.CREAD | termios.CLOCAL; a[3] = 0; a[4] = a[5] = BAUD
termios.tcsetattr(fd, termios.TCSANOW, a)


def crc(data, c=0xFFFF):
    for b in data:
        t = b ^ (c & 0xFF); t = (t ^ (t << 4)) & 0xFF
        c = ((c >> 8) ^ (t << 8) ^ (t << 3) ^ (t >> 4)) & 0xFFFF
    return c


seq = 0
sent = 0


def send(msgid, payload, extra):
    global seq, sent
    hdr = struct.pack("<BBBBBBBHB", 0xFD, len(payload), 0, 0, seq & 0xFF, 245, 190, msgid & 0xFFFF, msgid >> 16)
    seq += 1
    pkt = hdr + payload + struct.pack("<H", crc(hdr[1:] + payload + bytes([extra])))
    sent += os.write(fd, pkt)


end = time.time() + SECS
nxt_p = 0
got = 0
while time.time() < end:
    send(0, struct.pack("<IBBBBB", 0, 18, 8, 0, 4, 3), 50)
    if time.time() > nxt_p:
        send(20, struct.pack("<hBB16s", -1, 1, 1, b"MAV_1_CONFIG".ljust(16, b"\0")), 214)
        nxt_p = time.time() + 1
    t = time.time() + 0.2
    while time.time() < t:
        try:
            got += len(os.read(fd, 8192))
        except BlockingIOError:
            time.sleep(0.01)
print(f"telem2_send: sent {sent} bytes in {SECS:.0f} s, received {got} bytes")
os.close(fd)
