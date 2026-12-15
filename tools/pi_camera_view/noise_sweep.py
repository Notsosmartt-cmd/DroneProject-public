"""Runs on the Pi: the camera's noise at each gain, by brightness, from pairs of frames of a still scene. Numbers only; no
picture is kept.   python3 noise_sweep.py > noise_sweep.json"""
import json
import time

import numpy as np
from picamera2 import Picamera2

W, H = 1280, 960
cam = Picamera2()
cam.configure(cam.create_video_configuration(main={"size": (W, H), "format": "YUV420"}, controls={"FrameRate": 14}, buffer_count=4))
cam.start()
time.sleep(3)
m = cam.capture_metadata()
light = m["ExposureTime"] * m["AnalogueGain"]
wb, ccm = m["ColourGains"], m["ColourCorrectionMatrix"]
out = dict(auto=dict(exposure_ms=m["ExposureTime"] / 1000, gain=m["AnalogueGain"], lux=m.get("Lux"), colour_gains=wb,
                     colour_matrix=[round(x, 3) for x in ccm], colour_temperature=m.get("ColourTemperature")), gains={})


def frame():
    a = cam.capture_array("main").astype(np.float32)
    y = a[:H, :W]
    u = a[H:H + H // 4].reshape(H // 2, W // 2)
    v = a[H + H // 4:H + H // 2].reshape(H // 2, W // 2)
    return y, u, v


for g in (1.0, 2.0, 4.0, 8.0, 16.0):
    e = int(min(66000, light / g))
    cam.set_controls({"AeEnable": False, "AwbEnable": False, "ColourGains": wb, "AnalogueGain": g, "ExposureTime": e})
    time.sleep(1.0)
    # 16 by 16 blocks; in each brightness band the quieter third of them, so that something moving does not count
    S, M, C, U, Vv = [], [], [], [], []
    P = [frame() for _ in range(10)]
    b = lambda a, n=16: a[:a.shape[0] // n * n, :a.shape[1] // n * n].reshape(a.shape[0] // n, n, a.shape[1] // n, n).swapaxes(1, 2)  # noqa: E731
    for (y1, u1, v1), (y2, u2, v2) in zip(P[::2], P[1::2]):
        d = b((y1 - y2) / np.sqrt(2))
        d = d - d.mean((2, 3), keepdims=True)
        s2 = (d * d).mean((2, 3))
        S.append(np.sqrt(s2).ravel())
        M.append(b((y1 + y2) / 2).mean((2, 3)).ravel())
        C.append(np.stack([(d[..., :-k] * d[..., k:]).mean((2, 3)) / (s2 + 1e-6) for k in (1, 2)]
                          + [(d[..., :-k, :] * d[..., k:, :]).mean((2, 3)) / (s2 + 1e-6) for k in (1, 2)], -1).reshape(-1, 4))
        for L, p, q in ((U, u1, u2), (Vv, v1, v2)):
            e2 = b((p - q) / np.sqrt(2), 8)
            L.append((e2 - e2.mean((2, 3), keepdims=True)).std((2, 3)).ravel())
    S, M, C, U, Vv = (np.concatenate(x) for x in (S, M, C, U, Vv))
    rows, keep = {}, np.zeros(len(S), bool)
    for lo in range(0, 256, 16):
        k = np.flatnonzero((M >= lo) & (M < lo + 16) & (S > 0))
        if len(k) > 150:
            k = k[np.argsort(S[k])[: len(k) // 3]]
            keep[k] = True
            rows[lo + 8] = [float(np.median(S[k]))]
    corr, chroma = [C[keep].mean(0)], [[float(np.median(U[keep])), float(np.median(Vv[keep]))]]
    r = cam.capture_metadata()
    out["gains"][g] = dict(got_gain=round(r["AnalogueGain"], 2), exposure_ms=round(r["ExposureTime"] / 1000, 2), brightness=round(float(P[0][0].mean()), 1),
                           sd_by_brightness={k: round(float(np.mean(v)), 2) for k, v in rows.items()},
                           neighbours=[round(float(x), 2) for x in corr[0]],
                           chroma_sd=[round(x, 2) for x in np.mean(chroma, 0)])
cam.stop()
print(json.dumps(out))
