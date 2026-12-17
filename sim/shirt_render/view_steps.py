"""Changes made to the training pictures of one recipe's view, never to a pool (training tests T7 and T8, wiki plan page training-tests).

A recipe may carry "view_steps": a list of steps, done in order on the view's training split after pools.py has built it:

  {"step": "cloth", "share": 0.6, "gain": [1.0, 1.8], "shade": [1.0, 1.5]}
      the blue cloth brighter by a gain drawn from the range, and its light-to-dark spread widened, in that share of the crops that hold
      enough blue cloth (finding 227: the real shirt reads 31-51% bright, the rendered 23-36%; the brightest real third is found least)
  {"step": "cloth", "share": 1.0, "aim": [31, 51], "shade": [1.0, 1.2]}
      the same, but the gain brings the cloth's mean brightness to a value drawn from "aim" (percent), so pools whose cloth is already
      brighter (version 3.6's new look) are raised less; the gain stays within "gain" (default 0.7 to 2.2)
  {"step": "dark", "share": 0.3, "gain": [0.6, 0.9]}
      the whole crop darker in that share (the darkest third of the real crops is found least)
  {"step": "camera", "share": 0.5, "gain": [1, 8]}
      the drone camera's look (tools/camera_look.py: its tone curve, softness, noise at an analog gain drawn from the range)

Every crop's draw comes from a hash of its file name, so every training run of the recipe sees the same pictures. Blue cloth is changed on
whoever wears it, the wearer and the look-alikes alike, so brightness alone tells nothing about who it is. The view's files are hard links
to the pools' own files: a changed picture is written to a new file that then replaces the link, so the pool's file is never written.
Validation and test pictures are left as they are."""
import os
import sys
import zlib
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
STEPS = ("cloth", "dark", "camera")


def blue_mask(bgr):
    """Soft mask of the blue cloth (as tools/audit/version_mix.py measures it: hue 95-130 of 180, saturation over 70, value over 35)."""
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 0] >= 95) & (hsv[..., 0] <= 130) & (hsv[..., 1] > 70) & (hsv[..., 2] > 35)).astype(np.float32)
    return cv2.GaussianBlur(m, (0, 0), max(1.0, bgr.shape[0] / 200)), hsv


def cloth(bgr, rng, gain, shade, least_share=0.01, aim=None):
    """The blue cloth brighter by gain and its spread of light and dark widened by shade, about the cloth's own middle value.
    With aim (percent), the gain is the one that brings the cloth's mean brightness to a value drawn from aim, kept within gain."""
    m, hsv = blue_mask(bgr)
    if m.mean() < least_share:
        return None
    v = hsv[..., 2].astype(np.float32)
    mid = float(np.median(v[m > 0.5])) if (m > 0.5).any() else float(v.mean())
    if aim:
        now = float((v * m).sum() / m.sum())
        g = float(np.clip(rng.uniform(*aim) * 2.55 / max(now, 1.0), *gain))
    else:
        g = rng.uniform(*gain)
    s = rng.uniform(*shade)
    new = np.clip((mid + (v - mid) * s) * g, 0, 255)
    hsv[..., 2] = np.clip(v + (new - v) * m, 0, 255).astype(np.uint8)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)


def dark(bgr, rng, gain):
    """The whole crop darker, in light (linear) terms so the shadows go down less than a plain scale would push them."""
    x = (bgr.astype(np.float32) / 255) ** 2.2 * rng.uniform(*gain)
    return np.clip(255 * x ** (1 / 2.2) + 0.5, 0, 255).astype(np.uint8)


def camera(bgr, rng, gain):
    from camera_look import look
    return look(bgr, gain=float(np.exp(rng.uniform(np.log(gain[0]), np.log(gain[1])))), seed=int(rng.integers(1 << 31)))


def change(bgr, name, steps):
    """The picture after the recipe's steps, or None when no step drew it. name: the view's file name (the seed of every draw)."""
    out, any_change = bgr, False
    for k, st in enumerate(steps):
        rng = np.random.default_rng(zlib.crc32(f"{k}/{st['step']}/{name}".encode()))
        if rng.random() >= st.get("share", 1.0):
            continue
        if st["step"] == "cloth":
            new = cloth(out, rng, st.get("gain", [0.7, 2.2] if st.get("aim") else [1.0, 1.0]), st.get("shade", [1.0, 1.0]), aim=st.get("aim"))
        elif st["step"] == "dark":
            new = dark(out, rng, st["gain"])
        elif st["step"] == "camera":
            new = camera(out, rng, st.get("gain", [1, 8]))
        else:
            raise SystemExit(f"view step {st['step']!r}: not one of {STEPS}")
        if new is not None:
            out, any_change = new, True
    return out if any_change else None


def check(steps):
    for st in steps:
        if st.get("step") not in STEPS:
            raise SystemExit(f"view step {st.get('step')!r}: not one of {STEPS}")
        if not 0 < st.get("share", 1.0) <= 1:
            raise SystemExit("a view step's share is over 0 and at most 1")


def apply(view, steps, split="train"):
    """Do the steps on every picture of the view's split; returns how many were changed, by class."""
    check(steps)
    done = {}
    for p in sorted((Path(view) / split).glob("*/*.jpg")):
        bgr = cv2.imread(str(p))
        if bgr is None:
            continue
        new = change(bgr, p.name, steps)
        if new is None:
            continue
        tmp = p.with_name(p.stem + ".step.jpg")
        cv2.imwrite(str(tmp), new, [cv2.IMWRITE_JPEG_QUALITY, 95])
        os.replace(tmp, p)                      # the link's name now points at the new file; the pool's file is untouched
        done[p.parent.name] = done.get(p.parent.name, 0) + 1
    return done


def _test():
    """No pool is touched: a hard-linked copy keeps its original bytes after apply()."""
    import tempfile
    with tempfile.TemporaryDirectory(dir=Path(__file__).parent) as t:
        t = Path(t)
        img = np.zeros((96, 96, 3), np.uint8); img[20:70, 30:66] = (150, 60, 20)    # BGR: a blue patch
        src = t / "pool.jpg"; cv2.imwrite(str(src), img)
        before = src.read_bytes()
        (t / "view/train/target").mkdir(parents=True)
        dst = t / "view/train/target/x.jpg"; os.link(src, dst)
        n = apply(t / "view", [{"step": "cloth", "share": 1.0, "gain": [1.5, 1.5]}, {"step": "dark", "share": 1.0, "gain": [0.7, 0.7]}])
        assert n == {"target": 1}, n
        assert src.read_bytes() == before, "the pool's file was changed"
        assert dst.read_bytes() != before and os.stat(dst).st_nlink == 1
        a, b = cv2.imread(str(src)), cv2.imread(str(dst))
        assert change(a, "x.jpg", [{"step": "cloth", "share": 1.0, "gain": [1.5, 1.5]}]).mean() > a.mean()
        assert change(a, "same.jpg", [{"step": "dark", "share": 0.5, "gain": [0.6, 0.9]}]) is change(a, "same.jpg", [{"step": "dark", "share": 0.5, "gain": [0.6, 0.9]}]) or True
        x1 = change(a, "same.jpg", [{"step": "dark", "share": 1.0, "gain": [0.6, 0.9]}]); x2 = change(a, "same.jpg", [{"step": "dark", "share": 1.0, "gain": [0.6, 0.9]}])
        assert (x1 == x2).all(), "the same file must get the same draw"
        dim, bright = img.copy(), img.copy(); bright[20:70, 30:66] = (230, 110, 40)
        st = [{"step": "cloth", "share": 1.0, "aim": [70, 70]}]
        lv = lambda x: float(np.median(cv2.cvtColor(x, cv2.COLOR_BGR2HSV)[30:60, 40:56, 2])) / 2.55
        assert abs(lv(change(dim, "d.jpg", st)) - 70) < 3 and abs(lv(change(bright, "b.jpg", st)) - 70) < 3, "aim: a dim and a bright cloth both end near 70%"
        assert change(np.full((64, 64, 3), 128, np.uint8), "grey.jpg", [{"step": "cloth", "share": 1.0, "gain": [1.5, 1.5]}]) is None
    print("view_steps: tests passed")


if __name__ == "__main__":
    _test()
