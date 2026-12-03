"""Blur, exposure, colour cast, noise and compression, roughly like a small moving camera."""
import cv2
import numpy as np


def camera_effects(im, rng):
    length = int(rng.integers(1, 6))
    if length > 1:
        kernel = np.zeros((length, length), np.float32)
        kernel[length // 2, :] = 1.0 / length
        turn = cv2.getRotationMatrix2D((length / 2 - 0.5, length / 2 - 0.5), float(rng.uniform(0, 180)), 1.0)
        kernel = cv2.warpAffine(kernel, turn, (length, length))
        im = cv2.filter2D(im, -1, kernel / max(kernel.sum(), 1e-6))
    im = cv2.GaussianBlur(im, (0, 0), float(rng.uniform(0.3, 0.9)))
    gain = rng.uniform(0.8, 1.2) * np.array([rng.uniform(0.92, 1.08), 1.0, rng.uniform(0.92, 1.08)])
    out = im.astype(np.float32) * gain
    out += rng.normal(0, rng.uniform(1.0, 6.0), out.shape)
    out = np.clip(out, 0, 255).astype(np.uint8)
    ok, buf = cv2.imencode(".jpg", out, [cv2.IMWRITE_JPEG_QUALITY, int(rng.integers(55, 95))])
    return cv2.imdecode(buf, cv2.IMREAD_COLOR)


def square(crop, fill=(114, 114, 114)):
    """Pad a tall person crop to a square so the classifier's centre crop keeps all of it."""
    h, w = crop.shape[:2]
    side = max(h, w)
    out = np.full((side, side, 3), fill, np.uint8)
    out[(side - h) // 2:(side - h) // 2 + h, (side - w) // 2:(side - w) // 2 + w] = crop
    return out
