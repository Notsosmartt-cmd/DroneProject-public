"""Make a render look as the real AI Camera would have delivered it, from measurements of the owner's camera (2026-12-12).

    python tools/camera_look.py IN.png OUT.png [--gain 1] [--soft 0.88] [--k1 0] [--seed 1] [--sideways]
    from camera_look import look;  out = look(bgr, gain=4)

Where each part comes from (tools/audit/results/2026-12-12/camera_look/):
  tone       the camera's own brightness curve (its tuning file, rpi.contrast) in the place of the render's sRGB curve
  softness   clean edges rise over 2.76 px in a photo of a room, 1.58 px in our renders: a blur of 0.88 px makes up the
             difference (the focus as it was set on 2026-12-11; measured on one photo)
  noise      frame pairs of a still scene at five gains, by brightness (noise_sweep.json); neighbouring pixels go together a
             little (0.26), as the camera's own smoothing leaves them; colour noise over 2 by 2 pixels
  k1         lens bend: not measured; -0.12 is what two other measurements need to agree (finding 148). Off by default,
             because it moves the truth boxes too
Not in it: motion blur (depends on the flight), the white balance hunting, flare. Size: pictures of the node's size
(a person as many pixels tall as in a 1280 by 960 frame); resize before, not after.
"""
import argparse
import json
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np

DATA = Path(__file__).resolve().parents[1] / "tools/audit/results/2026-12-12/camera_look"


@lru_cache(None)
def curve():
    """A render's 8-bit value -> the camera's, through scene light."""
    tun = json.loads((DATA / "imx500_tuning.json").read_text())
    g = next(v for a in tun["algorithms"] for k, v in a.items() if k == "rpi.contrast")["gamma_curve"]
    x, y = np.array(g[::2]) / 65535, np.array(g[1::2]) / 65535
    s = np.arange(256) / 255
    lin = np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)
    cam = np.interp(lin, x, y)
    # the camera's exposure control sets its own level: keep mid-grey where the render has it
    k = np.interp(np.interp(0.46, s, lin), x, y)
    want = np.interp(0.46, y, x) / np.interp(0.46, s, lin)
    del k
    return np.clip(255 * np.interp(np.clip(lin * want, 0, 1), x, y), 0, 255).astype(np.float32), cam


@lru_cache(None)
def noise_table():
    d = json.loads((DATA / "noise_sweep.json").read_text())["gains"]
    gains = sorted(float(g) for g in d)
    T = []
    for g in gains:
        r = d[next(k for k in d if float(k) == g)]["sd_by_brightness"]
        b = sorted(int(k) for k in r)
        T.append(np.interp(np.arange(256), b, [r[str(k)] for k in b]))
    c = [np.mean(d[k]["chroma_sd"]) for k in sorted(d, key=float)]
    return np.log2(gains), np.array(T), np.array(c)


def look(bgr, gain=1.0, soft=0.88, k1=0.0, seed=None):
    rng = np.random.default_rng(seed)
    h, w = bgr.shape[:2]
    if k1:
        f = 980.0
        m = np.array([[f, 0, w / 2], [0, f, h / 2], [0, 0, 1]])
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        pts = cv2.undistortPoints(np.stack([xx, yy], -1).reshape(-1, 1, 2), m, np.array([k1, 0, 0, 0.0]), P=m).reshape(h, w, 2)
        bgr = cv2.remap(bgr, pts[..., 0], pts[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    x = curve()[0][bgr]
    if soft:
        x = cv2.GaussianBlur(x, (0, 0), soft)
    ycc = cv2.cvtColor(x / 255, cv2.COLOR_BGR2YCrCb)
    lg, T, C = noise_table()
    at = float(np.clip(np.log2(max(gain, 0.5)), lg[0], lg[-1]))
    sd = np.array([np.interp(at, lg, T[:, b]) for b in range(256)], np.float32)
    n = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 0.43)
    y = ycc[..., 0] * 255
    ycc[..., 0] = np.clip(y + n / n.std() * sd[np.clip(y, 0, 255).astype(np.uint8)], 0, 255) / 255
    c = float(np.interp(at, lg, C))
    for i in (1, 2):
        q = rng.standard_normal((h // 2 + 1, w // 2 + 1)).astype(np.float32) * c
        ycc[..., i] += cv2.resize(q, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)[:h, :w] / 255
    return np.clip(cv2.cvtColor(ycc, cv2.COLOR_YCrCb2BGR) * 255 + 0.5, 0, 255).astype(np.uint8)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--gain", type=float, default=1.0)
    ap.add_argument("--soft", type=float, default=0.88)
    ap.add_argument("--k1", type=float, default=0.0)
    ap.add_argument("--seed", type=int)
    ap.add_argument("--sideways", action="store_true", help="turn it as the mounted sensor has it")
    a = ap.parse_args()
    o = look(cv2.imread(a.src), a.gain, a.soft, a.k1, a.seed)
    cv2.imwrite(a.dst, cv2.rotate(o, cv2.ROTATE_90_CLOCKWISE) if a.sideways else o)
