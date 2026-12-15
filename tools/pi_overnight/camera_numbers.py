"""Runs on the Pi. A few seconds of the camera, reduced to numbers; NO PICTURE IS EVER WRITTEN TO DISK OR SENT.

    python3 camera_numbers.py OUT_DIR [REFERENCE.npy]

brightness, exposure and gain; sharpness; the sensor's noise by brightness (from frames of a still scene); frames lost;
and how far the view has moved since the first run of the night (the mount creeping), in degrees. The reference for that
is an edge map (outlines only) kept in /dev/shm (memory), gone when the Pi restarts.
"""
import csv
import json
import os
import sys
import time

import numpy as np
from picamera2 import Picamera2

out = sys.argv[1]
W, H, F = 1280, 960, 979.8                      # the sensor's own (sideways) picture
cam = Picamera2()
cam.configure(cam.create_video_configuration(main={"size": (W, H), "format": "YUV420"}, controls={"FrameRate": 30}, buffer_count=6))
cam.start()
time.sleep(3)
row = {"time": time.strftime("%Y-%m-%d %H:%M:%S")}


def gray():
    r = cam.capture_request()
    g = r.make_array("main")[:H, :W].astype(np.float32)
    m = r.get_metadata()
    r.release()
    return g, m


stamps, frames = [], []
for i in range(90):
    g, m = gray()
    stamps.append(m["SensorTimestamp"] / 1e6)
    if i == 0:
        row.update(exposure_ms=round(m["ExposureTime"] / 1000, 2), gain=round(m["AnalogueGain"], 2), lux=round(m.get("Lux", -1), 2))
    if i % 9 == 0:
        frames.append(g)
d = np.diff(stamps)
row.update(frame_ms_median=round(float(np.median(d)), 2), frame_ms_max=round(float(d.max()), 2), frames_late=int((d > 1.5 * np.median(d)).sum()))
# noise: same exposure and gain, a still scene; half the spread of the difference of two frames, by brightness
cam.set_controls({"AeEnable": False, "ExposureTime": m["ExposureTime"], "AnalogueGain": m["AnalogueGain"], "AwbEnable": False})
time.sleep(0.7)
A, B = gray()[0], gray()[0]
mean, diff = (A + B) / 2, A - B
row["brightness"] = round(float(mean.mean()), 1)
moved = float(np.mean(np.abs(diff) > 25))
row["moving_share"] = round(moved, 4)
for lo, hi in ((16, 40), (40, 80), (80, 130), (130, 200)):
    k = (mean >= lo) & (mean < hi) & (np.abs(diff) < 25)
    row[f"noise_sd_{lo}_{hi}"] = round(float(diff[k].std() / np.sqrt(2)), 2) if k.sum() > 5000 else ""
avg = np.mean(frames, axis=0)
lap = avg[1:-1, 1:-1] * 4 - avg[:-2, 1:-1] - avg[2:, 1:-1] - avg[1:-1, :-2] - avg[1:-1, 2:]
row["sharpness"] = round(float(lap.var()), 1)


def edges(a):
    a = a[::2, ::2]
    gx, gy = np.gradient(a)
    return np.hypot(gx, gy) * np.outer(np.hanning(a.shape[0]), np.hanning(a.shape[1]))


def shift(a, b):
    """Movement of b against a, pixels of the full picture (right, down), and how sure (peak over the rest)."""
    c = np.fft.fft2(b) * np.conj(np.fft.fft2(a))
    r = np.fft.fftshift(np.fft.ifft2(c / (np.abs(c) + 1e-6)).real)
    y, x = np.unravel_index(r.argmax(), r.shape)
    peak = r[y, x] / (r.std() + 1e-9)
    if 0 < y < r.shape[0] - 1 and 0 < x < r.shape[1] - 1:
        f = lambda l, c_, r_: 0.5 * (l - r_) / (l - 2 * c_ + r_ + 1e-12)  # noqa: E731
        dy, dx = f(r[y - 1, x], r[y, x], r[y + 1, x]), f(r[y, x - 1], r[y, x], r[y, x + 1])
    else:
        dy = dx = 0.0
    return 2 * (x + dx - r.shape[1] // 2), 2 * (y + dy - r.shape[0] // 2), peak


ref_path = "/dev/shm/mount_reference.npy"
e = edges(avg)
if not os.path.exists(ref_path):
    if row["brightness"] > 25:                   # a picture of the dark is no reference
        np.save(ref_path, e.astype(np.float32))
        row["mount"] = "reference taken"
else:
    x, y, sure = shift(np.load(ref_path), e)
    # the sensor's picture is turned: its x is the world's up (right edge up), its y is the drone's right
    row.update(moved_up_deg=round(float(np.degrees(np.arctan(x / F))), 3), moved_side_deg=round(float(np.degrees(np.arctan(y / F))), 3),
               match=round(float(sure), 1), mount="ok" if sure > 12 else "no match (dark or the scene changed)")
cam.stop()
COLS = ["time", "brightness", "lux", "exposure_ms", "gain", "sharpness", "moving_share", "noise_sd_16_40", "noise_sd_40_80", "noise_sd_80_130",
        "noise_sd_130_200", "frame_ms_median", "frame_ms_max", "frames_late", "moved_up_deg", "moved_side_deg", "match", "mount"]
f = os.path.join(out, "camera_numbers.csv")
new = not os.path.exists(f)
with open(f, "a", newline="") as h:
    w = csv.DictWriter(h, COLS, restval="", extrasaction="ignore")
    if new:
        w.writeheader()
    w.writerow(row)
print(json.dumps(row))
