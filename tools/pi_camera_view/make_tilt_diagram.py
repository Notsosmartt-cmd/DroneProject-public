"""Draws docs/qav250-reference/camera-tilt-diagram.png: which angle to set on the AI Camera and how.

    python -I tools/pi_camera_view/make_tilt_diagram.py [--tilt 25]

All numbers come from the published lens (66.3 degrees along the sensor's long side, which the rolled mount makes the
world's up and down), the follow goal in sim/flight_profile.json (lens 2.0 m up, wearer 1.8 m, band 1.8 to 3.2 m behind)
and plain trigonometry. Nothing here is measured on the drone.
"""
import argparse
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Polygon, Rectangle

ap = argparse.ArgumentParser()
ap.add_argument("--tilt", type=float, default=25.0)
a = ap.parse_args()
T = a.tilt
HALF = 66.3 / 2          # half of the view along the sensor's long side = up and down on this mount
H_LENS, H_WEARER, STAND = 2.0, 1.8, 2.5
NEAR, FAR = 1.8, 3.2     # the follow band (sim/flight_profile.json, rung r25)
rad = math.radians
head_ang = lambda d: math.degrees(math.atan((H_LENS - H_WEARER) / d))
feet_ang = lambda d: math.degrees(math.atan(H_LENS / d))
centre_tilt = (head_ang(FAR) + feet_ang(NEAR)) / 2
top_margin = head_ang(FAR) - (T - HALF)
bot_margin = (T + HALF) - feet_ang(NEAR)

fig = plt.figure(figsize=(17, 18), dpi=120)
gs = fig.add_gridspec(3, 2, height_ratios=[1.0, 0.95, 0.75], width_ratios=[1.0, 1.0], hspace=0.12, wspace=0.06,
                      left=0.03, right=0.985, top=0.962, bottom=0.05)
fig.suptitle(f"AI Camera tilt: set the lens {T:.0f} degrees below level (side view, drone level)", fontsize=22, weight="bold")

# ---------------------------------------------------------------- A: side view
ax = fig.add_subplot(gs[0, :])
ax.set_aspect("equal")
ax.set_xlim(-2.0, 5.2)
ax.set_ylim(-0.55, 3.15)
ax.axis("off")
ax.plot([-2.0, 5.2], [0, 0], color="#8b6b3d", lw=3)
ax.text(5.15, 0.07, "ground", ha="right", color="#8b6b3d", fontsize=13)
# drone (side, level), nose to the right
ax.add_patch(Rectangle((-1.45, 1.83), 1.4, 0.1, color="#444"))
ax.add_patch(Rectangle((-1.2, 1.93), 0.8, 0.12, color="#666"))
for x in (-1.35, -0.2):
    ax.add_patch(Rectangle((x - 0.01, 1.75), 0.02, 0.08, color="#444"))
    ax.plot([x - 0.28, x + 0.28], [2.12, 2.12], color="#999", lw=3)
ax.annotate("", xy=(-0.45, 2.34), xytext=(-1.15, 2.34), arrowprops=dict(arrowstyle="-|>", color="#444", lw=2))
ax.text(-0.8, 2.41, "front of the drone", ha="center", fontsize=12, color="#444")
# the viewable wedge
x_end = 4.7
top_y = H_LENS + x_end * math.tan(rad(HALF - T))
x_ground = H_LENS / math.tan(rad(T + HALF))
ax.add_patch(Polygon([(0, H_LENS), (x_end, top_y), (x_end, 0), (x_ground, 0)], closed=True, color="#ffe680", alpha=0.35, lw=0))
ax.plot([0, x_end], [H_LENS, top_y], color="#c9a400", lw=2)
ax.plot([0, x_ground], [H_LENS, 0], color="#c9a400", lw=2)
# level line and optical axis
ax.plot([0, x_end], [H_LENS, H_LENS], ls="--", color="#555", lw=2)
ax.text(x_end, H_LENS + 0.05, "level: the lens's own height", ha="right", fontsize=12, color="#555")
L = 2.3
ax.add_patch(FancyArrowPatch((0, H_LENS), (L * math.cos(rad(T)), H_LENS - L * math.sin(rad(T))), arrowstyle="-|>",
                             mutation_scale=28, color="#d11", lw=3.5))
ax.text(1.48, 1.0, "the way the lens points", color="#d11", fontsize=15, weight="bold", rotation=-T, ha="center", va="center", rotation_mode="anchor")
ax.add_patch(Arc((0, H_LENS), 2.0, 2.0, theta1=-T, theta2=0, color="#d11", lw=3))
ax.text(1.18, 1.62, f"{T:.0f}°", color="#d11", fontsize=28, weight="bold")
ax.text(-1.95, 2.98, f"TILT = {T:.0f}° DOWN\nthe angle to set and to measure:\nbetween 'level' and where the lens points",
        fontsize=15, color="#d11", weight="bold", va="top", bbox=dict(boxstyle="round", fc="white", ec="#d11"))
# camera body
cam = Polygon([(-0.05, H_LENS + 0.14), (0.0, H_LENS + 0.14), (0.0, H_LENS - 0.14), (-0.05, H_LENS - 0.14)], closed=True, color="k")
ax.add_patch(cam)
ax.plot(0, H_LENS, "ko", ms=9)
# wearer
wx = STAND
ax.add_patch(Circle((wx, 1.70), 0.1, fc="#4a7bd0", ec="k"))
ax.plot([wx, wx], [1.6, 0.9], color="#4a7bd0", lw=9, solid_capstyle="round")
ax.plot([wx, wx - 0.1], [0.95, 0.0], color="#2b4f96", lw=6, solid_capstyle="round")
ax.plot([wx, wx + 0.1], [0.95, 0.0], color="#2b4f96", lw=6, solid_capstyle="round")
ax.text(wx + 0.22, 1.05, "wearer 1.8 m,\n2.5 m ahead\n(the follow goal)", fontsize=13, va="center")
# lines to head and feet
ax.plot([0, wx], [H_LENS, 1.8], color="#333", lw=1.2, ls=":")
ax.plot([0, wx], [H_LENS, 0.0], color="#333", lw=1.2, ls=":")
ax.text(wx + 0.2, 1.78, f"head {head_ang(wx):.1f}° below level", fontsize=12, ha="left", color="#333")
ax.text(1.5, 0.78, f"feet {feet_ang(wx):.1f}° below level", fontsize=11.5, ha="center", va="top", color="#333", rotation=-feet_ang(wx), rotation_mode="anchor")
# dimensions
ax.annotate("", xy=(-1.65, 0.0), xytext=(-1.65, H_LENS), arrowprops=dict(arrowstyle="<->", lw=1.6))
ax.text(-1.72, 1.0, "lens 2.0 m up", rotation=90, va="center", ha="right", fontsize=12)
ax.annotate("", xy=(0, -0.2), xytext=(wx, -0.2), arrowprops=dict(arrowstyle="<->", lw=1.6))
ax.text(wx / 2, -0.43, "2.5 m", ha="center", fontsize=12)
# picture edges
ax.text(x_end - 0.05, top_y + 0.08, f"top of the picture: {HALF - T:.0f}° above level", ha="right", fontsize=13, color="#8a6d00")
ax.text(x_ground - 0.05, 0.12, f"bottom of the picture reaches the ground\n{x_ground:.1f} m ahead ({T + HALF:.0f}° below level)",
        ha="right", fontsize=12, color="#8a6d00")
ax.text(3.35, 0.62, f"yellow = what the camera sees\n(66° up and down: the camera is rolled,\nso its long side is the vertical)",
        fontsize=12, color="#8a6d00", ha="left", va="top")

# ---------------------------------------------------------------- B: the board, the wedge, the angle
ax = fig.add_subplot(gs[1, 0])
ax.set_aspect("equal")
ax.set_xlim(-9, 52)
ax.set_ylim(-7, 46)
ax.axis("off")
ax.set_title("How to angle it: tilt the board's top forward", fontsize=17, weight="bold", loc="left")
bx, by = 6.0, 0.0
BL = 25.0                                    # the board's height, mm (the board is 25 x 24 mm)
u = (math.sin(rad(T)), math.cos(rad(T)))     # along the board, its top leaning forward
n = (math.cos(rad(T)), -math.sin(rad(T)))    # out of the lens
top = (bx + BL * u[0], by + BL * u[1])
ax.add_patch(Rectangle((bx - 4, by), 4, 40, fc="#ddd", ec="#888", hatch="///"))
ax.text(bx - 2, 41.0, "what the board is\nfixed to (side view)", fontsize=12, ha="left", va="bottom", color="#555")
wedge_t = BL * math.sin(rad(T))
ax.add_patch(Polygon([(bx, by), (bx, top[1]), top], closed=True, fc="#f4b183", ec="#c55a11", lw=2))
ax.annotate(f"wedge of tape or foam:\n{wedge_t:.0f} mm thick at the top,\nnothing at the bottom\n(0.42 x the board's height)",
            xy=(bx + 2.2, top[1] - 4), xytext=(22, 40), fontsize=13, color="#c55a11", va="top",
            arrowprops=dict(arrowstyle="-|>", color="#c55a11", lw=2))
bt = 1.6
board = [(bx, by), top, (top[0] + bt * n[0], top[1] + bt * n[1]), (bx + bt * n[0], by + bt * n[1])]
ax.add_patch(Polygon(board, closed=True, fc="#1b7f3b", ec="k", lw=1.5))
mid = (bx + 12.5 * u[0] + bt * n[0], by + 12.5 * u[1] + bt * n[1])
lens_w, lens_d = 9.0, 6.0
lens = [(mid[0] - lens_w / 2 * u[0], mid[1] - lens_w / 2 * u[1]), (mid[0] + lens_w / 2 * u[0], mid[1] + lens_w / 2 * u[1]),
        (mid[0] + lens_w / 2 * u[0] + lens_d * n[0], mid[1] + lens_w / 2 * u[1] + lens_d * n[1]),
        (mid[0] - lens_w / 2 * u[0] + lens_d * n[0], mid[1] - lens_w / 2 * u[1] + lens_d * n[1])]
ax.add_patch(Polygon(lens, closed=True, fc="#222", ec="k"))
tip = (mid[0] + lens_d * n[0], mid[1] + lens_d * n[1])
ax.add_patch(FancyArrowPatch(tip, (tip[0] + 24 * n[0], tip[1] + 24 * n[1]), arrowstyle="-|>", mutation_scale=24, color="#d11", lw=3.5))
ax.plot([tip[0], tip[0] + 27], [tip[1], tip[1]], ls="--", color="#555", lw=2)
ax.add_patch(Arc(tip, 30, 30, theta1=-T, theta2=0, color="#d11", lw=3))
ax.text(tip[0] + 15.5, tip[1] - 5.0, f"{T:.0f}°", color="#d11", fontsize=22, weight="bold")
ax.text(tip[0] + 27, tip[1] + 1.0, "level", color="#555", fontsize=13, ha="right")
ax.text(tip[0] + 8.2, tip[1] - 7.6, "the lens points here", color="#d11", fontsize=13, rotation=-T, ha="center", va="center", rotation_mode="anchor")
ax.plot([bx - 4, bx + 14], [by, by], color="#888", lw=1.5)
ax.text(bx - 4, by - 5.2, "the bottom of the board stays where it is", fontsize=12, color="#333")
ax.annotate("", xy=(49, 20), xytext=(36, 20), arrowprops=dict(arrowstyle="-|>", lw=2.5, color="#444"))
ax.text(42.5, 22.0, "front of the drone", fontsize=12, ha="center", color="#444")

# ---------------------------------------------------------------- C: why this angle
ax = fig.add_subplot(gs[1, 1])
tilts = sorted(set([0, 10, 15, 20, T, 30, 35, 40]))
ax.set_title("Why this angle: what each tilt sees", fontsize=17, weight="bold", loc="left")
g_lo, g_hi = head_ang(FAR), feet_ang(NEAR)
ax.axvspan(g_lo, g_hi, color="#9be39b", alpha=0.55)
ax.text((g_lo + g_hi) / 2, -0.95, f"the wearer, head to feet,\n{NEAR} to {FAR} m behind", ha="center", va="center", fontsize=12.5, color="#1b6b1b", weight="bold")
ax.axvline(0, color="#555", ls="--", lw=1.5)
ax.text(1.2, len(tilts) - 0.25, "level", fontsize=12, color="#555", va="center")
for i, t in enumerate(tilts):
    lo, hi = t - HALF, t + HALF
    best = abs(t - T) < 1e-9
    room = min(g_lo - lo, hi - g_hi)
    ax.barh(i, hi - lo, left=lo, color="#ffb300" if best else "#f2c94c", edgecolor="k" if best else "#888",
            lw=3 if best else 1, height=0.62)
    ax.text(lo - 1.5, i, f"{t:.0f}°", ha="right", va="center", fontsize=14, weight="bold" if best else None, color="#d11" if best else "k")
    if room < 0:
        verdict = "feet cut off at 1.8 m" if hi < g_hi else "head cut off at 3.2 m"
        col = "#a33"
    else:
        verdict = f"room for ±{room:.0f}° of pitch"
        col = "#1b6b1b"
    if best:
        verdict = "BEST: " + verdict
    ax.text(82, i, verdict, va="center", fontsize=12, color=col, weight="bold" if best else None)
ax.set_xlim(-46, 140)
ax.set_ylim(len(tilts) - 0.1, -1.7)
ax.set_yticks([])
ax.set_xlabel("degrees below level; each bar is the up-and-down span of the picture at that tilt", fontsize=12)
for sp in ("top", "right", "left"):
    ax.spines[sp].set_visible(False)

# ---------------------------------------------------------------- D: the steps
ax = fig.add_subplot(gs[2, :])
ax.axis("off")
ax.set_xlim(0, 100)
ax.set_ylim(0, 100)
ax.set_title("How to measure the angle and check it", fontsize=17, weight="bold", loc="left")
frac_top = 100 * (0.5 - math.tan(rad(T)) / (2 * math.tan(rad(HALF))))
steps = [
    "Put the drone on a table with its top plate level: a phone laid on the plate reads 0.0° both ways (slip something under the legs).",
    "Hold a flat card against the front of the lens. Stand the phone against the card, in a level or inclinometer app, and read how far the card leans from straight up.\n"
    "The TOP of the card leans forward when the lens looks down. (If the app reads from flat, the tilt is 90° minus its reading.)",
    f"Aim for {T:.0f}°. Anything from {T - 3:.0f}° to {T + 3:.0f}° is fine; below 15° the feet are cut off at the follow distance, above 35° the head leaves the picture.",
    f"Check in the live view (the upright page): tape a line on a far wall at exactly the lens's own height. At {T:.0f}° it should sit about {frac_top:.0f}% of the picture's height\n"
    f"below its top edge ({0 + 50:.0f}% means no tilt at all).",
    "Fix it firmly (tape slips, and then every measurement is wrong), then measure again by the wall method in docs/CAMERA_ANGLE_GUIDE.md,\nwhich also gives the turn to the left.",
]
y = 90
for k, text in enumerate(steps, 1):
    ax.text(1.2, y - (3 if "\n" in text else 0), str(k), fontsize=15, weight="bold", color="white", ha="center", va="center",
            bbox=dict(boxstyle="circle", fc="#d11", ec="none", pad=0.3))
    ax.text(3.2, y - (3 if "\n" in text else 0), text, fontsize=13, va="center", ha="left")
    y -= 22 if "\n" in text else 15
fig.text(0.03, 0.012, f"Worked out from the published lens (66° up and down, 52° left and right on this rolled mount), the follow goal (lens 2.0 m up, wearer 1.8 m, "
        f"{NEAR}-{FAR} m behind)\nand trigonometry; not measured on the drone. The centre of the green band is {centre_tilt:.0f}°.\n"
        "The drone leans up to about 10° when it brakes or accelerates hard, which slides the picture's span by the same amount.", fontsize=11, color="#555", va="bottom")

out = Path(__file__).resolve().parents[2] / "docs" / "qav250-reference" / "camera-tilt-diagram.png"
fig.savefig(out)
print(out, "centre tilt %.1f, margins top %.1f bottom %.1f" % (centre_tilt, top_margin, bot_margin))
