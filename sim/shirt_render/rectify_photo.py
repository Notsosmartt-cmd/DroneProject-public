"""Straighten a flat-lay photo onto the floor plane using grout-line crossings of the square floor tiles.

    python -I rectify_photo.py PHOTO OUT.png PX_PER_TILE  "x,y,i,j" "x,y,i,j" ...  [--crop i0,j0,i1,j1]

Each point is a grout crossing at pixel (x, y) in the photo, on tile-grid line (i, j). At least four, not all
on one line; more are fitted by least squares. The output shows the floor from straight above, PX_PER_TILE
pixels to a tile, covering the grid box given by --crop (tile units, may be fractional or negative).
Prints the mean fit error in pixels. The tile size in centimetres comes from measure_paper.py.
"""
import sys

import cv2
import numpy as np


def main():
    photo, out, ppt = sys.argv[1], sys.argv[2], float(sys.argv[3])
    crop = next((sys.argv[k + 1] for k, a in enumerate(sys.argv) if a == "--crop"), None)
    pts = [a for a in sys.argv[4:] if a.count(",") == 3 and a != crop]
    src = np.float32([[float(v) for v in p.split(",")[:2]] for p in pts])
    grid = np.float32([[float(v) for v in p.split(",")[2:]] for p in pts])
    i0, j0, i1, j1 = (float(v) for v in crop.split(",")) if crop else (grid[:, 0].min(), grid[:, 1].min(), grid[:, 0].max(), grid[:, 1].max())
    dst = (grid - [i0, j0]) * ppt
    h, _ = cv2.findHomography(src, dst, 0)
    back = cv2.perspectiveTransform(src[None], h)[0]
    print("fit error px (output):", round(float(np.linalg.norm(back - dst, axis=1).mean()), 2))
    im = cv2.imread(photo)
    size = (int(round((i1 - i0) * ppt)), int(round((j1 - j0) * ppt)))
    cv2.imwrite(out, cv2.warpPerspective(im, h, size, flags=cv2.INTER_CUBIC))
    np.save(out.rsplit(".", 1)[0] + "_H.npy", h)
    print(out, size)


if __name__ == "__main__":
    main()
