"""The person finder of all simulated flights on the NVIDIA card (wiki problem S34). On the real drone the camera's chip does this work; in the
simulator the processor did, 34 to 52 ms a picture, and no more than two flights at once kept their picture rate.

    python tools/sim_detector/server.py [PORT]     on Windows; runs until it is ended, and starts relay.py inside Ubuntu (18770)

A flight uses it with the node setting detector_server=/run/user/1000/sim_detector_PORT.sock. The node sends the picture it would give its own network
(640 x 640, BGR), this answers with the same raw boxes (cx, cy, w, h, score of a person) from the same weights, yolo11n.pt; check_same.py
compares the two. takeoff_slots.py starts one of its own for each set, with a port of its own, so that no set depends on another's."""
import os
import socket
import struct
import subprocess
import sys
import threading
import time

import numpy as np

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PORT, CALLS = int(sys.argv[1]) if len(sys.argv) > 1 else 18770, 12
SOCKET = f"/run/user/1000/sim_detector_{PORT}.sock"
# SIM_DETECTOR_TURNED=1: as the drone's chip has it (problem D20): the detector turned for the sideways camera with plain padding, asked with
# the picture turned; its boxes sit 17 to 71 px of 1280 too high. Without it nothing changes. For flights that should have the chip's fault
TURNED = os.environ.get("SIM_DETECTOR_TURNED") == "1"
WEIGHTS = REPO + "/sources/downloads/yolo/" + ("yolo11n_turned.pt" if TURNED else "yolo11n.pt")
lock, count = threading.Lock(), [0, 0.0]


def load():
    import torch
    from ultralytics import YOLO
    m = YOLO(WEIGHTS).model.fuse().eval().cuda()

    def find(bgr, min_score):
        with lock, torch.inference_mode():
            t = time.perf_counter()
            x = torch.from_numpy(bgr).cuda().flip(2).permute(2, 0, 1)[None].float() / 255
            if TURNED:
                x = torch.rot90(x, -1, [2, 3]).contiguous()             # clockwise: the world's up at the right edge
            y = m(x)
            y = (y[0] if isinstance(y, (list, tuple)) else y)[0]         # 84 rows (box, 80 classes; a person is the first) by 8400
            r = y[:5, y[4] >= min_score].T.contiguous().cpu().numpy().astype(np.float32)
            if TURNED:                                                  # and the boxes back: x = y', y = 640 - x', width and height change places
                r = np.ascontiguousarray(np.c_[r[:, 1], 640 - r[:, 0], r[:, 3], r[:, 2], r[:, 4]])
            count[0] += 1
            count[1] += time.perf_counter() - t
        return r
    for _ in range(5):
        find(np.full((640, 640, 3), 114, np.uint8), 0.5)
    return find


def take(s, n, buf):
    v = memoryview(buf)[:n]
    while n:
        k = s.recv_into(v[-n:], n)
        if not k:
            raise ConnectionError
        n -= k


def call(find):
    buf = bytearray(640 * 640 * 3)
    while True:
        try:
            s = socket.create_connection(("127.0.0.1", PORT), timeout=5)
        except OSError:
            time.sleep(0.5)
            continue
        s.settimeout(None)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        try:
            while True:
                head = bytearray(12)
                take(s, 12, head)
                mark, size, least = struct.unpack("<4sif", head)
                if mark != b"SD01" or size != 640:
                    raise ConnectionError
                take(s, size * size * 3, buf)
                r = find(np.frombuffer(buf, np.uint8).reshape(size, size, 3), least)
                s.sendall(struct.pack("<i", len(r)) + r.tobytes())
        except OSError:
            s.close()


def main():
    find = load()
    here = "/mnt/" + REPO[0].lower() + REPO[2:].replace("\\", "/") + "/tools/sim_detector"
    relay = subprocess.Popen(["wsl", "-d", "Ubuntu-24.04", "--", "python3", "-I", "-u", here + "/relay.py", SOCKET, str(PORT)], stdin=subprocess.PIPE)      # it ends when this pipe closes
    for _ in range(CALLS):
        threading.Thread(target=call, args=(find,), daemon=True).start()
    print("detector server ready on the graphics card", flush=True)
    n = 0
    while relay.poll() is None:
        time.sleep(60)
        if count[0] > n:
            print(f"{time.strftime('%H:%M')} {count[0]} pictures, {1000 * count[1] / count[0]:.1f} ms each", flush=True)
            n = count[0]
    sys.exit("the relay inside Ubuntu ended")


if __name__ == "__main__":
    main()
