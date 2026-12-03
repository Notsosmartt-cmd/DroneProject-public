"""Build clean shirt textures: flat colour, the heart from the owner's photo, sleeve lettering
from the retailer's front photo (local reference only; out/ is not in git).

Run after prep_shirt.py:
    python make_textures.py ../../sources/downloads/boohoo-bmm99297/bmm99297_cobalt_xl.jpg
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent / "out"
BASE = np.array((14, 45, 112), float)      # near the blue in the owner's photos
# size L oversized, inferred (see the wiki page), metres
FLAT_HALF = 0.31            # half of the flat chest width
LENGTH = 0.85               # depth of the torso texture below the front collar
HEART = dict(width=0.46, height=0.40, top=0.13)
SLEEVE_ARC_M = 0.41         # distance round the arm
LETTER = dict(width=0.115, t0=0.28, t1=0.92)   # lettering size and span, shoulder (0) to cuff (1)


def noise(h, w, seed):
    rng = np.random.default_rng(seed)
    fine = rng.normal(0, 1, (h, w))
    soft = cv2.GaussianBlur(rng.normal(0, 1, (h, w)), (0, 0), 14) * 14
    return (fine * 0.018 + soft * 0.016)[..., None]


def cloth(h, w, seed):
    return np.clip(BASE * (1 + noise(h, w, seed)), 0, 255)


BLANK = "--blank" in sys.argv            # cloth only, for checking what the classifier relies on
TARGET_DIR = OUT / "blank" if BLANK else OUT
TARGET_DIR.mkdir(exist_ok=True)


def paste(canvas, alpha, x0, y0):
    if BLANK:
        return
    h, w = alpha.shape
    a = alpha[..., None]
    white = np.array((228, 229, 232), float)
    canvas[y0:y0 + h, x0:x0 + w] = canvas[y0:y0 + h, x0:x0 + w] * (1 - a) + white * a


# torso front and back: x covers the flat width of one side, y runs down from the collar
W, H = 1240, 1700
front, back = cloth(H, W, 1), cloth(H, W, 2)
yy, xx = np.mgrid[0:H, 0:W].astype(float)
mx, my = (xx / W - 0.5) * 2 * FLAT_HALF, yy / H * LENGTH
for canvas, strength in ((front, 0.22), (back, 0.10)):      # faded spray wash
    glow = np.exp(-((mx / 0.13) ** 2 + ((my - 0.32) / 0.22) ** 2))[..., None]
    canvas += glow * strength * (np.array((70, 100, 165)) - BASE * 0.4)

tex = np.asarray(Image.open(OUT / "front_texture.png").convert("RGB"))
crop = tex[112:434, 352:736]                    # the heart in out/front_texture.png
hsv = cv2.cvtColor(crop, cv2.COLOR_RGB2HSV).astype(float)
alpha = np.clip((hsv[..., 2] - 105) / 70, 0, 1) * np.clip((150 - hsv[..., 1]) / 60, 0, 1)
size = (int(HEART["width"] / (2 * FLAT_HALF) * W), int(HEART["height"] / LENGTH * H))
alpha = np.clip(cv2.resize(alpha, size, interpolation=cv2.INTER_CUBIC), 0, 1)
paste(front, alpha, (W - size[0]) // 2, int(HEART["top"] / LENGTH * H))
Image.fromarray(np.clip(front, 0, 255).astype(np.uint8)).save(TARGET_DIR / "torso_front.png")
Image.fromarray(np.clip(back, 0, 255).astype(np.uint8)).save(TARGET_DIR / "torso_back.png")

# sleeves: u goes once round the arm (0.5 = front), v runs shoulder (top) to cuff
photo = np.asarray(Image.open(sys.argv[1]).convert("RGB").resize((1000, 1500), Image.LANCZOS))
AXES = {  # top and bottom of each lettering run and its half width, in the 1000 x 1500 photo
    "R": ((112, 628), (138, 1088), 74),     # viewer's left = wearer's right arm
    "L": ((722, 580), (783, 1052), 62),
}
# sleeve outlines, picked by eye: the lettering is as bright as the backdrop, so brightness alone fails
OUTLINES = {
    "R": [(100, 520), (76, 640), (59, 700), (56, 800), (66, 900), (86, 1050), (101, 1150), (121, 1193),
          (200, 1178), (204, 1100), (209, 1000), (198, 900), (180, 760), (160, 640), (150, 540)],
    "L": [(718, 430), (744, 520), (764, 620), (779, 700), (789, 800), (798, 900), (802, 1000), (806, 1085),
          (788, 1145), (716, 1135), (708, 1000), (680, 880), (661, 760), (665, 650), (670, 540), (690, 430)],
}
SW, SH = 1024, 1400
strips = []
for arm, (top, bottom, half) in AXES.items():
    top, bottom = np.array(top, float), np.array(bottom, float)
    d = (bottom - top) / np.linalg.norm(bottom - top)
    across = np.array((d[1], -d[0]))        # points to the viewer's right
    quad = np.float32([top - across * half, top + across * half, bottom + across * half, bottom - across * half])
    dw, dh = int(LETTER["width"] / SLEEVE_ARC_M * SW), int((LETTER["t1"] - LETTER["t0"]) * SH)
    m = cv2.getPerspectiveTransform(quad, np.float32([(0, 0), (dw, 0), (dw, dh), (0, dh)]))
    inside = np.zeros(photo.shape[:2], np.uint8)
    cv2.fillPoly(inside, [np.array(OUTLINES[arm], np.int32)], 255)
    white = np.clip((photo.min(axis=2).astype(float) - 165) / 45, 0, 1) * (inside / 255)
    alpha = np.clip(cv2.warpPerspective(white.astype(np.float32), m, (dw, dh), flags=cv2.INTER_CUBIC), 0, 1)
    sleeve = cloth(SH, SW, 3 if arm == "R" else 4)
    # centre the lettering between the front of the arm and its outer side
    centre = 0.5 + (-1 if arm == "R" else 1) * 0.14
    paste(sleeve, alpha, int(centre * SW - dw / 2), int(LETTER["t0"] * SH))
    Image.fromarray(sleeve.astype(np.uint8)).save(TARGET_DIR / f"sleeve_{arm}.png")
    strips.append(sleeve.astype(np.uint8))
Image.fromarray(np.hstack([np.clip(front, 0, 255).astype(np.uint8)[:SH, :], *strips])).resize((1640, 700)).save(TARGET_DIR / "textures_check.png")
