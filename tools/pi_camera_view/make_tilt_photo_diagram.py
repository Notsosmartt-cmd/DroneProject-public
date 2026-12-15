"""Draws docs/qav250-reference/camera-tilt-photo-setup.png: how to measure the camera's tilt from its mount.

    python -I tools/pi_camera_view/make_tilt_photo_diagram.py

A card is held flat against the front of the lens; a string with a weight hangs from the card's top. Seen from the
side, the string is vertical (gravity) and the card leans with its top forward by the camera's tilt. Measured with a
ruler (or from a photo taken straight from the side): tilt = atan(gap / drop).
"""
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, FancyArrowPatch, Polygon, Rectangle

T = 16.0                       # drawn tilt (degrees); the real value is what is being measured
rad = math.radians
fig = plt.figure(figsize=(16, 9), dpi=120)
gs = fig.add_gridspec(1, 2, width_ratios=[1.35, 1], left=0.02, right=0.99, top=0.88, bottom=0.04, wspace=0.05)
fig.suptitle("Measure the camera's tilt with a card and a string (side view, drone level)", fontsize=21, weight="bold")

# ------------------------------------------------------------ side view (units: cm)
ax = fig.add_subplot(gs[0, 0])
ax.set_aspect("equal")
ax.set_xlim(-14, 19)
ax.set_ylim(-5.2, 25.5)
ax.axis("off")
ax.plot([-14, 19], [0, 0], color="#8b6b3d", lw=4)
ax.text(18.7, 0.6, "table", ha="right", color="#8b6b3d", fontsize=13)
# the drone: frame plate, Pi, fan plate (simple), nose to the right
ax.add_patch(Rectangle((-14, 3.0), 12.5, 0.8, color="#444"))
ax.add_patch(Rectangle((-11, 3.8), 8.5, 2.8, color="#2e7d32", alpha=0.85))
ax.add_patch(Rectangle((-8.5, 6.6), 5.5, 1.2, color="#555"))
ax.add_patch(Rectangle((-13.2, 0), 0.8, 3.0, color="#444"))
ax.add_patch(Rectangle((-3.2, 0), 0.8, 3.0, color="#444"))
ax.annotate("", xy=(-3.5, 10.8), xytext=(-12.5, 10.8), arrowprops=dict(arrowstyle="-|>", lw=2.5, color="#555"))
ax.text(-8, 11.5, "front of the drone", ha="center", fontsize=13, color="#555")
# camera board (25 mm) leaning top-forward by T, lens on its front
base = (-1.0, 3.8)
u = (math.sin(rad(T)), math.cos(rad(T)))
n = (math.cos(rad(T)), -math.sin(rad(T)))
top = (base[0] + 2.5 * u[0], base[1] + 2.5 * u[1])
ax.add_patch(Polygon([base, top, (top[0] + 0.16 * n[0], top[1] + 0.16 * n[1]), (base[0] + 0.16 * n[0], base[1] + 0.16 * n[1])], color="#1b7f3b"))
mid = (base[0] + 1.25 * u[0] + 0.16 * n[0], base[1] + 1.25 * u[1] + 0.16 * n[1])
lens = [(mid[0] - 0.45 * u[0], mid[1] - 0.45 * u[1]), (mid[0] + 0.45 * u[0], mid[1] + 0.45 * u[1]),
        (mid[0] + 0.45 * u[0] + 0.6 * n[0], mid[1] + 0.45 * u[1] + 0.6 * n[1]), (mid[0] - 0.45 * u[0] + 0.6 * n[0], mid[1] - 0.45 * u[1] + 0.6 * n[1])]
ax.add_patch(Polygon(lens, color="#111"))
P0 = (mid[0] + 0.6 * n[0], mid[1] + 0.6 * n[1])   # the lens's front
ax.plot(*P0, "o", color="#d11", ms=8)
ax.annotate("front of the lens", xy=P0, xytext=(-9.5, 14.2), fontsize=13, color="#d11", arrowprops=dict(arrowstyle="-|>", color="#d11", lw=1.8))
# the card: flat on the lens front, rising from the lens
Lc = 11.0
Tt = (P0[0] + Lc * u[0], P0[1] + Lc * u[1])
w = 0.22
ax.add_patch(Polygon([P0, Tt, (Tt[0] + w * n[0], Tt[1] + w * n[1]), (P0[0] + w * n[0], P0[1] + w * n[1])], color="#e8a317", ec="#8a5a00"))
ax.text(Tt[0] + 1.3, Tt[1] - 1.3, "card, held flat against\nthe lens, rising from it", fontsize=13, color="#8a5a00", va="top")
# the string and weight
ax.plot([Tt[0], Tt[0]], [Tt[1], P0[1] - 3.2], color="#1565c0", lw=2.5)
ax.plot(Tt[0], P0[1] - 3.6, "s", color="#1565c0", ms=12)
ax.text(Tt[0] + 0.9, P0[1] - 2.0, "string and a weight (a nut),\nhanging free: it is vertical", fontsize=13, color="#1565c0", va="top")
ax.plot(*Tt, "o", color="#1565c0", ms=7)
ax.text(Tt[0] + 0.7, Tt[1] + 0.7, "string tied here", fontsize=12, color="#1565c0")
# the two lengths to measure
ax.plot([P0[0], Tt[0]], [P0[1], P0[1]], color="#555", lw=1.2, ls=":")
ax.annotate("", xy=(Tt[0], P0[1] - 0.7), xytext=(P0[0], P0[1] - 0.7), arrowprops=dict(arrowstyle="<->", lw=2.5, color="#c62828"))
ax.text((P0[0] + Tt[0]) / 2, P0[1] - 1.5, "gap", fontsize=17, color="#c62828", weight="bold", ha="center", va="top")
ax.annotate("", xy=(Tt[0] + 2.4, P0[1]), xytext=(Tt[0] + 2.4, Tt[1]), arrowprops=dict(arrowstyle="<->", lw=2.5, color="#2e7d32"))
ax.text(Tt[0] + 2.9, (P0[1] + Tt[1]) / 2, "drop", fontsize=17, color="#2e7d32", weight="bold", va="center")
ax.plot([Tt[0], Tt[0] + 2.7], [P0[1], P0[1]], color="#2e7d32", lw=1, ls=":")
ax.add_patch(Arc(Tt, 7, 7, theta1=-90 - T, theta2=-90 + 0, color="#d11", lw=3))
ax.text(Tt[0] - 1.3, Tt[1] - 5.2, "tilt", fontsize=17, color="#d11", weight="bold", ha="right")
ax.text(-13.5, 25.0, "tilt = atan( gap / drop )", fontsize=22, weight="bold", color="#d11",
        bbox=dict(boxstyle="round", fc="white", ec="#d11"))
ax.text(-13.5, 22.2, "gap: level distance from the string to the lens front\ndrop: height of the string's tie point above the lens\n"
        f"examples: drop 100 mm, gap 29 mm = 16°;  gap 47 mm = 25°\none millimetre of gap is about 0.6° at a drop of 100 mm", fontsize=13, va="top", color="#222")

# ------------------------------------------------------------ top view and rules
ax = fig.add_subplot(gs[0, 1])
ax.set_xlim(0, 20)
ax.set_ylim(0, 28)
ax.axis("off")
ax.set_title("If you photograph it: stand here", fontsize=17, weight="bold", loc="left")
ax.add_patch(Rectangle((3.0, 21), 9, 2.4, fc="#444"))
ax.add_patch(Rectangle((11.0, 20.7), 1.4, 3.0, fc="#1b7f3b"))
ax.annotate("", xy=(15, 22.2), xytext=(12.6, 22.2), arrowprops=dict(arrowstyle="-|>", lw=2.5, color="#555"))
ax.text(15.3, 22.2, "front", fontsize=13, va="center", color="#555")
ax.text(4.0, 24.4, "the drone from above", fontsize=13, color="#333")
ax.add_patch(Rectangle((10.3, 9.0), 2.4, 3.6, fc="#222", ec="k", lw=2))
ax.text(11.5, 7.9, "phone", fontsize=14, ha="center", weight="bold")
ax.annotate("", xy=(11.7, 20.2), xytext=(11.5, 13.0), arrowprops=dict(arrowstyle="-|>", lw=3, color="#d11"))
ax.text(12.6, 16.6, "1.5 to 2 m,\nstraight out from\nthe drone's side,\nlooking at the lens", fontsize=13, color="#d11", va="center")
ax.add_patch(Arc((11.5, 20.5), 5, 5, theta1=200, theta2=340, color="#999", lw=2))
ax.text(6.4, 17.8, "within 15°\nof square-on", fontsize=12, color="#777", ha="center")
rules = ["Phone at the lens's height, held level, zoomed 2 x.",
         "Card, string and lens all in the photo, sharp.",
         "Drone level: a phone on its top plate reads 0.0°.",
         "Photo from the drone's left side, then the right.",
         "Three photos each; touch nothing between them."]
for i, r in enumerate(rules):
    ax.text(0.2, 5.4 - i * 1.25, "• " + r, fontsize=12.5, color="#222")
ax.set_ylim(-0.2, 28)

out = Path(__file__).resolve().parents[2] / "docs" / "qav250-reference" / "camera-tilt-photo-setup.png"
fig.savefig(out)
print(out)
