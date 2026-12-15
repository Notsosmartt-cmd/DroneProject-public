"""Make the "other printed long sleeve" look-alike: the shirt's own blank cloth with a different white print.

    python -I make_other_print.py [TEXTURES_DIR]        (default out/real; writes TEXTURES_DIR/other_print/*.png)
    python -I make_other_print.py [TEXTURES_DIR] --variants   also other_print_2 .. other_print_4 (version 3.5, C22)

Version 3.5 (row 14, candidate C22) adds three more prints, so the look-alike is not one memorised shape:
  2: rows of short dashes along each sleeve where the shirt's lettering runs (the nearest to the shirt), a block of
     dashes on the chest;  3: a round badge on the chest, one long stripe down each sleeve;
  4: a wide band of block letters across the chest, short word-like blocks on the upper sleeves.

Version 3.2 adds a look-alike that wears the same blue cloth with a print that is not the shirt's: on the front a
white five-pointed star with two bars of block shapes under it, in about the place and size of the heart; on each
sleeve three white bands across the forearm and upper arm where the shirt carries its lettering; the back stays
plain. The ink colour and its texture come from the real print (the mean colour of the white print pixels, and the
cloth grain of the blank texture showing through), so the only difference from the target is the shape of the print.
The textures are made from the owner's shirt photos, so they stay on this machine (out/ is not in git).
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
SRC = Path(ARGS[0]) if ARGS else HERE / "out" / "real"


def ink_colour(slot):
    a = np.asarray(Image.open(SRC / f"{slot}.png").convert("RGB")).astype(np.float32)
    m = a.min(2) > 150
    return a[m].mean(0) if m.any() else np.array([225.0, 225.0, 220.0])


def apply(slot, mask, ink, folder="other_print"):
    blank = np.asarray(Image.open(SRC / "blank" / f"{slot}.png").convert("RGB")).astype(np.float32)
    grain = blank.mean(2, keepdims=True) / max(1.0, float(blank.mean()))
    alpha = np.asarray(mask.filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)[..., None] / 255.0
    printed = np.clip(ink[None, None, :] * (0.92 + 0.08 * grain), 0, 255)
    out = blank * (1 - alpha) + printed * alpha
    (SRC / folder).mkdir(exist_ok=True)
    Image.fromarray(out.astype(np.uint8)).save(SRC / folder / f"{slot}.png")
    return float(alpha.mean())


def star(draw, cx, cy, r_out, r_in):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = r_out if k % 2 == 0 else r_in
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=255)


def main():
    report = {}
    # front: the heart's box is x 133-1100, y 199-930 on a 1104 x 1684 texture
    w, h = Image.open(SRC / "blank" / "torso_front.png").size
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    star(d, 0.56 * w, 0.30 * h, 0.27 * w, 0.11 * w)
    for row, y in enumerate((0.47 * h, 0.53 * h)):
        x = 0.22 * w
        for k in range(6 - row):
            bw = (0.07 + 0.02 * ((k * 7 + row * 3) % 3)) * w
            d.rectangle([x, y, x + bw, y + 0.035 * h], fill=255)
            x += bw + 0.025 * w
    report["torso_front"] = apply("torso_front", m, ink_colour("torso_front"))
    # back: plain, as on the shirt
    report["torso_back"] = apply("torso_back", Image.new("L", Image.open(SRC / "blank" / "torso_back.png").size, 0), ink_colour("torso_front"))
    # sleeves: the lettering runs over y 395-1399 of a 1024 x 1400 texture; three bands across instead
    for slot in ("sleeve_L", "sleeve_R"):
        w, h = Image.open(SRC / "blank" / f"{slot}.png").size
        m = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(m)
        for y in (0.36, 0.58, 0.80):
            d.rectangle([0, y * h, w, (y + 0.06) * h], fill=255)
        report[slot] = apply(slot, m, ink_colour(slot))
    print("share of each texture covered by the other print:", {k: round(v, 3) for k, v in report.items()})


def variants():
    """Version 3.5's three more prints (other_print_2 .. other_print_4)."""
    for v in (2, 3, 4):
        rng = random.Random(v)
        folder = f"other_print_{v}"
        report = {}
        w, h = Image.open(SRC / "blank" / "torso_front.png").size
        m = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(m)
        if v == 2:
            for row in range(4):
                x, y = 0.25 * w, (0.24 + 0.05 * row) * h
                while x < 0.8 * w:
                    bw = rng.uniform(0.02, 0.06) * w
                    d.rectangle([x, y, x + bw, y + 0.025 * h], fill=255)
                    x += bw + rng.uniform(0.012, 0.03) * w
        elif v == 3:
            d.ellipse([0.42 * w, 0.18 * h, 0.72 * w, 0.18 * h + 0.30 * w], fill=255)
            d.ellipse([0.47 * w, 0.18 * h + 0.05 * w, 0.67 * w, 0.18 * h + 0.25 * w], fill=0)
        else:
            x = 0.15 * w
            while x < 0.85 * w:
                bw = rng.uniform(0.05, 0.09) * w
                d.rectangle([x, 0.34 * h, x + bw, 0.42 * h], fill=255)
                d.rectangle([x + 0.25 * bw, 0.36 * h, x + 0.75 * bw, 0.40 * h], fill=0)
                x += bw + 0.02 * w
        report["torso_front"] = apply("torso_front", m, ink_colour("torso_front"), folder)
        report["torso_back"] = apply("torso_back", Image.new("L", Image.open(SRC / "blank" / "torso_back.png").size, 0), ink_colour("torso_front"), folder)
        for slot in ("sleeve_L", "sleeve_R"):
            w, h = Image.open(SRC / "blank" / f"{slot}.png").size
            m = Image.new("L", (w, h), 0)
            d = ImageDraw.Draw(m)
            if v == 2:          # dashes along the sleeve where the lettering runs (y 395-1399 of 1400)
                for col in (0.40, 0.55):
                    y = 0.30 * h
                    while y < 0.97 * h:
                        bh = rng.uniform(0.025, 0.06) * h
                        d.rectangle([col * w, y, (col + 0.09) * w, y + bh], fill=255)
                        y += bh + rng.uniform(0.01, 0.025) * h
            elif v == 3:
                d.rectangle([0.45 * w, 0.30 * h, 0.55 * w, 0.97 * h], fill=255)
            else:
                y = 0.30 * h
                for _ in range(3):
                    bh = rng.uniform(0.05, 0.08) * h
                    d.rectangle([0.35 * w, y, 0.65 * w, y + bh], fill=255)
                    y += bh + 0.04 * h
            report[slot] = apply(slot, m, ink_colour(slot), folder)
        print(folder, {k: round(x, 3) for k, x in report.items()})


if __name__ == "__main__":
    if "--variants" in sys.argv:
        variants()
    else:
        main()
