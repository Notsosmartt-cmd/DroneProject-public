"""The drone camera as a camera, for the version 3.2 generator (vision track step 11).

Lens: the Raspberry Pi AI Camera's published figures (product brief RP-008147-DS, September 2024, read 2026-12-08):
66.3 +-3 degrees horizontal and 52.3 +-3 vertical field of view (a 4:3 sensor), focal length 4.74 mm, F1.79. The renders
draw the horizontal field of view from that range and render 4:3. Distortion is not published; a mild barrel term is
drawn from a small range (an estimate). If the camera is calibrated on the bench later, its figures replace these.

Per still, applied to the saved image (display values), all recorded in the still's meta:
- exposure time by light (bright sun short, overcast and dusk longer; estimates from typical small-sensor
  auto-exposure), and the sensor gain that goes with it;
- motion blur whose direction and length follow the drone's turn and the exposure time: the yaw rate is drawn (the
  node caps it at 30 degrees a second; half the stills are a near-still hover), blur in pixels = rate x exposure x focal
  length in pixels, mostly horizontal, plus a little vibration blur in any direction;
- rolling shutter: rows are read top to bottom over a readout time (20-33 ms, an estimate), so a turning camera
  shears the image sideways by rate x readout x focal length in pixels;
- exposure and white-balance swings; noise that grows with gain (shot noise with signal, read noise);
- lens and window conditions for variety (not copied from any footage): veiling haze or flare that lifts the blacks
  (a contrast loss), dirt smudges, water drops, and glass in front of the lens (a faint reflection and a tint);
- JPEG compression as a video stream would apply.
The label rule counts what washes the print out: contrast loss multiplies the readable print like fog transmittance,
and the motion blur in pixels divides it as before (prepare.py, pool.json "label_rule").
"""
import math

import bpy
import numpy as np

HFOV = (63.3, 69.3)
ASPECT = 4 / 3
EXPOSURE_S = {"sun": (1 / 2000, 1 / 400), "low_sun": (1 / 1000, 1 / 200), "overcast": (1 / 500, 1 / 100),
              "dim": (1 / 200, 1 / 50)}


def draw(rng, light_kind, weather_kind, width, hfov=None):
    """Camera settings for one still (rng: random.Random of the camera's own stream). hfov: the horizontal field of
    view already drawn for the still (the camera is set before the camera place is searched), else drawn here."""
    hfov = rng.uniform(*HFOV) if hfov is None else hfov
    dim = weather_kind in ("fog", "rain", "dawn_dusk") or light_kind == "overcast" and rng.random() < 0.3
    lo, hi = EXPOSURE_S["dim" if dim else light_kind if light_kind in EXPOSURE_S else "overcast"]
    exposure_s = math.exp(rng.uniform(math.log(lo), math.log(hi)))
    gain = max(1.0, (exposure_s / lo) ** 0.5 * (4.0 if dim else 1.5) * rng.uniform(0.7, 1.3))
    hover = rng.random() < 0.5
    yaw_deg_s = rng.uniform(0, 4) if hover else rng.uniform(4, 30)
    focal_px = (width / 2) / math.tan(math.radians(hfov) / 2)
    turn_blur = math.radians(yaw_deg_s) * exposure_s * focal_px
    vib = rng.uniform(0, 1.5) if rng.random() < 0.5 else 0.0
    readout_s = rng.uniform(0.020, 0.033)
    lens = {}
    if rng.random() < 0.15:
        lens["haze"] = rng.uniform(0.05, 0.30)                  # veiling glare: share of the image lifted toward grey-white
    if rng.random() < 0.08:
        lens["flare"] = {"x": rng.uniform(0, 1), "y": rng.uniform(0, 0.5), "strength": rng.uniform(0.1, 0.4)}
    if rng.random() < 0.08:
        lens["dirt"] = rng.uniform(0.05, 0.25)
    if rng.random() < (0.25 if weather_kind == "rain" else 0.03):
        lens["drops"] = rng.randint(3, 25)
    if rng.random() < 0.05:
        lens["glass"] = {"reflect": rng.uniform(0.04, 0.15), "tint": [rng.uniform(0.9, 1.0), rng.uniform(0.95, 1.0), rng.uniform(0.95, 1.05)]}
    return {"hfov_deg": round(hfov, 2), "exposure_s": round(exposure_s, 5), "gain": round(gain, 2), "yaw_deg_s": round(yaw_deg_s, 1),
            "turn_blur_px": round(turn_blur, 2), "vibration_px": round(vib, 2), "vibration_deg": round(rng.uniform(0, 180), 1),
            "readout_s": round(readout_s, 4), "rs_skew_px": round(math.radians(yaw_deg_s) * readout_s * focal_px * rng.choice((-1, 1)), 2),
            "distortion_k1": round(rng.uniform(-0.06, 0.0), 3), "wb": [round(rng.uniform(0.92, 1.08), 3), 1.0, round(rng.uniform(0.92, 1.08), 3)],
            "exposure_swing": round(rng.uniform(0.85, 1.15), 3), "jpeg_quality": rng.randint(40, 90) if rng.random() < 0.7 else 0,
            "seed": rng.randrange(2 ** 31), "lens": lens}


def blur_px(cam):
    """Total motion blur length in pixels, for the label rule."""
    return round(math.hypot(cam["turn_blur_px"], cam["vibration_px"]), 2)


def contrast_loss(cam):
    """Share of the print's contrast lost to haze, flare, dirt and glass (0 = none), for the label rule."""
    lens = cam["lens"]
    keep = (1 - lens.get("haze", 0.0)) * (1 - 0.5 * lens.get("dirt", 0.0)) * (1 - (lens.get("glass") or {}).get("reflect", 0.0))
    if "flare" in lens:
        keep *= 1 - 0.5 * lens["flare"]["strength"]
    return round(1 - keep, 3)


def _shift(img, dx, dy):
    """Shift by whole pixels with the edge repeated (no wrap-around)."""
    h, w = img.shape[:2]
    ys = np.clip(np.arange(h) - dy, 0, h - 1)
    xs = np.clip(np.arange(w) - dx, 0, w - 1)
    return img[ys][:, xs]


def _line_blur(rgb, length, angle_deg):
    steps = max(2, int(round(length)) + 1)
    a = math.radians(angle_deg)
    acc = np.zeros_like(rgb)
    for k in range(steps):
        t = (k / (steps - 1) - 0.5) * length
        acc += _shift(rgb, int(round(t * math.cos(a))), int(round(t * math.sin(a))))
    return acc / steps


def _box_blur(x, r):
    if r < 1:
        return x
    k = 2 * r + 1
    c = np.cumsum(np.pad(x, ((r + 1, r), (0, 0), (0, 0)), mode="edge"), axis=0)
    x = (c[k:] - c[:-k]) / k
    c = np.cumsum(np.pad(x, ((0, 0), (r + 1, r), (0, 0)), mode="edge"), axis=1)
    return (c[:, k:] - c[:, :-k]) / k


def apply(path, cam):
    """Apply the camera to the saved image in place (PNG kept). Returns the meta to record."""
    g = np.random.default_rng(cam["seed"])
    img = bpy.data.images.load(str(path), check_existing=False)
    w, h = img.size
    px = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    rgb = px[..., :3][::-1].copy()                                   # top row first
    # lens distortion (radial, about the centre)
    k1 = cam["distortion_k1"]
    if k1:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx, ny = (xx - w / 2) / (w / 2), (yy - h / 2) / (w / 2)
        f = 1 + k1 * (nx * nx + ny * ny)
        sx = np.clip(np.rint(w / 2 + nx * f * (w / 2)), 0, w - 1).astype(np.int32)
        sy = np.clip(np.rint(h / 2 + ny * f * (w / 2)), 0, h - 1).astype(np.int32)
        rgb = rgb[sy, sx]
    # rolling shutter: each row read later than the one above, so a turning camera shears the image
    skew = cam["rs_skew_px"]
    if abs(skew) >= 0.5:
        for row in range(h):
            dx = int(round(skew * (row / (h - 1) - 0.5)))
            if dx:
                rgb[row] = np.concatenate([np.repeat(rgb[row, :1], max(dx, 0), 0), rgb[row, :w - dx]]) if dx > 0 else \
                    np.concatenate([rgb[row, -dx:], np.repeat(rgb[row, -1:], -dx, 0)])
    # motion blur: the turn (horizontal) and vibration (any direction)
    if cam["turn_blur_px"] >= 1.0:
        rgb = _line_blur(rgb, cam["turn_blur_px"], 0.0)
    if cam["vibration_px"] >= 1.0:
        rgb = _line_blur(rgb, cam["vibration_px"], cam["vibration_deg"])
    lens = cam["lens"]
    if "glass" in lens:
        ref = _box_blur(rgb[:, ::-1], 6)
        rgb = rgb * (1 - lens["glass"]["reflect"]) + ref * lens["glass"]["reflect"] + 0.02
        rgb = rgb * np.array(lens["glass"]["tint"], np.float32)
    if "haze" in lens:
        veil = np.array([0.85, 0.87, 0.9], np.float32) * float(np.percentile(rgb, 90))
        rgb = rgb * (1 - lens["haze"]) + veil * lens["haze"]
    if "flare" in lens:
        fl = lens["flare"]
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        d = np.hypot(xx - fl["x"] * w, yy - fl["y"] * h) / w
        rgb = rgb + (fl["strength"] * np.exp(-d / 0.25))[..., None] * np.array([1.0, 0.95, 0.85], np.float32)
    if "dirt" in lens:
        blot = _box_blur(g.random((h // 16 + 1, w // 16 + 1, 1)).astype(np.float32), 1)
        blot = np.kron(blot, np.ones((16, 16, 1), np.float32))[:h, :w]
        blot = _box_blur((blot - blot.mean()) / (blot.std() + 1e-6), 4)
        rgb = rgb * (1 - lens["dirt"] * 0.5 * np.clip(blot, 0, None)) + lens["dirt"] * 0.15 * np.clip(-blot, 0, None)
    if "drops" in lens:
        soft = _box_blur(rgb, 5)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        for _ in range(lens["drops"]):
            cx, cy, r = g.uniform(0, w), g.uniform(0, h), g.uniform(0.01, 0.05) * w
            m = (np.hypot(xx - cx, yy - cy) < r)[..., None]
            rgb = np.where(m, soft * 1.04 + 0.01, rgb)
    # exposure and white-balance swing, then sensor noise growing with gain
    rgb = rgb * cam["exposure_swing"] * np.array(cam["wb"], np.float32)
    sigma = 0.6 * cam["gain"] / 255
    rgb = rgb + g.normal(0, 1, rgb.shape).astype(np.float32) * (np.sqrt(np.clip(rgb, 0, 1)) * sigma * 1.5 + sigma * 0.5)
    px[..., :3] = np.clip(rgb, 0, 1)[::-1]
    img.pixels.foreach_set(px.ravel())
    q = cam["jpeg_quality"]
    if q:
        tmp = path.with_suffix(".tmp.jpg")
        img.file_format = "JPEG"
        img.save(filepath=str(tmp), quality=q)
        bpy.data.images.remove(img)
        img = bpy.data.images.load(str(tmp), check_existing=False)
        img.pixels.foreach_get(px.ravel())
    img.file_format = "PNG"
    img.save(filepath=str(path))
    bpy.data.images.remove(img)
    if q:
        tmp.unlink(missing_ok=True)
    return {**cam, "motion_blur_px": blur_px(cam), "contrast_loss": contrast_loss(cam)}
