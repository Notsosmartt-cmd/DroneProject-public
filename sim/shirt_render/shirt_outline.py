"""Compare the 3D shirt's flat outline with the real shirt's, laid flat on the floor tiles (outline-overlap check).

    python -I shirt_outline.py PHOTO_DIR PROFILES.json OUT_DIR

PHOTO_DIR holds the flat-lay photos (make_textures_real.py's PHOTOS); PROFILES.json comes from shirt_profile.py.
Real outline: each photo is straightened on the tile grid and the blue cloth masked, as make_textures_real.py does.
  torso: flat width every centimetre below the front neckline seam (back photo: below the back neck, less the
         7 cm the back neck sits higher), from the armpits to the hem;
  sleeves: flat width every centimetre from where the sleeve meets the side seam to the cuff.
Each cut is drawn as a flat outline (torso: centred bands; sleeve: a strip) and scored by overlap with the real
outline (IoU = shared area / combined area), for the torso and for the sleeves separately.
Writes OUT_DIR/outline_scores.json and OUT_DIR/outline_<cut>.png.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np

from make_textures_real import NECK_DROP_M, PHOTOS, PPT, PX_PER_M, body_bounds, rectify, shirt_mask, sleeve_strips

ARMPIT_CM = 24          # torso compared from here down: above it the flat sleeves join the body outline


def real_outline(photo_dir):
    torso, sleeves, info = [], [], {}
    for view in ("front", "paper", "back"):
        cfg = PHOTOS[view]
        im, valid = rectify(photo_dir, cfg, PPT)
        mask = shirt_mask(im, valid)
        neck_y = cfg["neck"][1] * PPT / 500
        top = neck_y + (NECK_DROP_M * PX_PER_M if view == "back" else 0)
        x_l, x_r, hem = body_bounds(mask, neck_y)
        cx = (x_l + x_r) // 2
        prof = []
        for d in range(0, int((hem - top) / PX_PER_M * 100) + 1):
            y = int(top + d / 100 * PX_PER_M)
            xs = np.nonzero(mask[y])[0]
            runs = np.split(xs, np.nonzero(np.diff(xs) > 1)[0] + 1)
            r = next((r for r in runs if len(r) and r[0] <= cx <= r[-1]), None)
            prof.append(np.nan if r is None else (r[-1] - r[0]) / PX_PER_M * 100)
        torso.append(prof)
        info[view] = {"hem_below_neckline_cm": round((hem - top) / PX_PER_M * 100, 1)}
        strips = sleeve_strips(np.repeat(mask[..., None], 3, 2).astype(np.float32), mask, (x_l, x_r, hem))
        for side in ("viewer_left", "viewer_right"):
            px, py = strips[side + "_map"]
            width = np.hypot(px[:, -1] - px[:, 0], py[:, -1] - py[:, 0]) / 0.95 / PX_PER_M * 100   # map is trimmed 1% + 4%
            length = strips[side + "_len_cm"]
            cm = np.arange(0, int(length) + 1)
            sleeves.append(np.interp(cm, np.linspace(0, length, len(width)), width))
            info[view][side + "_len_cm"] = length
    n = max(len(p) for p in torso)
    torso = np.nanmedian(np.array([p + [np.nan] * (n - len(p)) for p in torso]), 0)
    n = max(len(s) for s in sleeves)
    # a sleeve photo that ran off the image is shorter; the median uses whatever covers each centimetre
    sleeve = np.nanmedian(np.array([np.r_[s, [np.nan] * (n - len(s))] for s in sleeves]), 0)
    return torso, sleeve, info


def model_sleeve(rows):
    """Sleeve width from the cut square to the arm, from where the sleeve is fully round (past the armhole) to the cuff."""
    a = np.array(rows)
    w = a[:, 1]
    on = np.nonzero(w > 1)[0]
    w = w[on[0]:on[-1] + 1]
    return w


def draw_torso(widths, start, scale=4):
    h = len(widths)
    img = np.zeros((h * scale, 80 * scale), bool)
    for d, w in enumerate(widths):
        if d < start or not np.isfinite(w):
            continue
        half = int(w / 2 * scale)
        img[d * scale:(d + 1) * scale, 40 * scale - half:40 * scale + half] = True
    return img


def draw_strip(widths, scale=4):
    img = np.zeros((40 * scale, max(1, len(widths)) * scale), bool)
    for d, w in enumerate(widths):
        if np.isfinite(w):
            half = int(w / 2 * scale)
            img[20 * scale - half:20 * scale + half, d * scale:(d + 1) * scale] = True
    return img


def iou(a, b):
    h, w = max(a.shape[0], b.shape[0]), max(a.shape[1], b.shape[1])
    pa, pb = np.zeros((h, w), bool), np.zeros((h, w), bool)
    pa[:a.shape[0], :a.shape[1]], pb[:b.shape[0], :b.shape[1]] = a, b
    return float((pa & pb).sum() / max(1, (pa | pb).sum())), pa, pb


def overlay(pa, pb):
    img = np.full(pa.shape + (3,), 255, np.uint8)
    img[pa & pb] = (150, 150, 150)
    img[pa & ~pb] = (60, 60, 220)        # real only: red
    img[~pa & pb] = (220, 120, 40)       # 3D only: blue
    return img


def main():
    photo_dir, profiles, out = Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    real_torso, real_sleeve, info = real_outline(photo_dir)
    real_t = draw_torso(real_torso, ARMPIT_CM)
    real_s = draw_strip(real_sleeve)
    scores = {"real": {"torso_flat_width_cm": [round(float(x), 1) for x in real_torso[ARMPIT_CM::5]],
                       "sleeve_flat_width_cm": [round(float(x), 1) for x in real_sleeve[::5]],
                       "sleeve_len_cm": len(real_sleeve) - 1, "photos": info}}
    for name, p in profiles.items():
        torso = np.array([w for _, w in p["torso"]])
        sleeve = np.nanmean([np.r_[model_sleeve(p["sleeves"][s]), [np.nan] * 200][:200] for s in "LR"], 0)
        sleeve = sleeve[np.isfinite(sleeve)]
        t_iou, pa, pb = iou(real_t, draw_torso(torso, ARMPIT_CM))
        s_iou, qa, qb = iou(real_s, draw_strip(sleeve))
        scores[name] = {"cut": p["cut"], "torso_iou": round(t_iou, 3), "sleeve_iou": round(s_iou, 3),
                        "hem_below_neckline_cm": p["hem_below_neckline_cm"], "sleeve_len_cm": len(sleeve),
                        "torso_flat_width_cm": [round(float(x), 1) for x in torso[ARMPIT_CM::5]],
                        "sleeve_flat_width_cm": [round(float(x), 1) for x in sleeve[::5]]}
        a, b = overlay(pa, pb), overlay(qa, qb)
        canvas = np.full((max(a.shape[0], b.shape[0]) + 40, a.shape[1] + b.shape[1] + 20, 3), 255, np.uint8)
        canvas[40:40 + a.shape[0], :a.shape[1]] = a
        canvas[40:40 + b.shape[0], a.shape[1] + 20:] = b
        cv2.putText(canvas, f"{name}: torso IoU {t_iou:.3f}, sleeve IoU {s_iou:.3f} (grey both, red real only, blue 3D only)",
                    (4, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        cv2.imwrite(str(out / f"outline_{name}.png"), canvas)
        print(name, "torso", round(t_iou, 3), "sleeve", round(s_iou, 3), "hem", p["hem_below_neckline_cm"], "sleeve len", len(sleeve), flush=True)
    (out / "outline_scores.json").write_text(json.dumps(scores, indent=1))


if __name__ == "__main__":
    main()
