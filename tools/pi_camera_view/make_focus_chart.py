"""Makes the printable focus chart: tools/pi_camera_view/focus_chart_A4_landscape.png

    python -I tools/pi_camera_view/make_focus_chart.py

A4 landscape, 200 dpi. Print it at 100% (no "fit to page"; 297 x 210 mm). Every check is 5 mm, a Siemens star sits in
the middle. At 2.5 m a 5 mm check is about 2.2 pixels of the camera's 1280 x 960 picture, so a lens that is in focus
shows crisp black and white checks and one that is not shows grey. The chart fills the focus meter's box of
tools/pi_camera_view/camera_stream.py (the box is 8% of the picture width, 102 px = 5.3 degrees, about 23 cm at 2.5 m).
"""
import math
from pathlib import Path

import cv2
import numpy as np

DPI = 200
PX_PER_MM = DPI / 25.4
W, H = round(297 * PX_PER_MM), round(210 * PX_PER_MM)
CHECK_MM = 5.0

img = np.full((H, W), 255, np.uint8)
n = round(CHECK_MM * PX_PER_MM)
yy, xx = np.indices((H, W))
img[((xx // n) + (yy // n)) % 2 == 0] = 0

# Siemens star in the middle, on a white disc with a black ring
cx, cy, r = W // 2, H // 2, round(50 * PX_PER_MM)
cv2.circle(img, (cx, cy), r + 6, 255, -1)
spokes = 36
for k in range(spokes):
    a0 = 2 * math.pi * k / spokes
    a1 = a0 + math.pi / spokes
    pts = np.array([[cx, cy], [cx + r * math.cos(a0), cy + r * math.sin(a0)], [cx + r * math.cos(a1), cy + r * math.sin(a1)]])
    cv2.fillPoly(img, [pts.astype(np.int32)], 0)
cv2.circle(img, (cx, cy), r + 6, 0, 4)

# a label strip along the bottom, outside the pattern the meter looks at
strip = round(14 * PX_PER_MM)
img[H - strip:, :] = 255
text = "FOCUS CHART  print at 100% on A4 landscape (297 x 210 mm), checks are 5 mm  |  put it 2.5 to 3 m from the camera, filling the yellow box"
cv2.putText(img, text, (20, H - strip // 3), cv2.FONT_HERSHEY_SIMPLEX, 0.62, 0, 1, cv2.LINE_AA)
cv2.rectangle(img, (0, 0), (W - 1, H - 1), 0, 6)

out = Path(__file__).with_name("focus_chart_A4_landscape.png")
cv2.imencode(".png", img, [cv2.IMWRITE_PNG_COMPRESSION, 9])[1].tofile(str(out))
print(out, img.shape, "bytes", out.stat().st_size)
