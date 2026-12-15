---
title: >-
  Finding 144: A close wearer reads too far because they turn side-on and their hands leave the picture
category: projects
tags: [drone, finding, audit]
node: finding
id: 144
number: 144
status: recorded
sources:
  - "conversation"
created: 2026-12-12T03:56:24Z
updated: 2026-12-12T03:56:24Z
summary: >-
  A close wearer reads too far because they turn side-on and their hands leave the picture
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 144: A close wearer reads too far because they turn side-on and their hands leave the picture

> **Flown with the camera level.** The owner tilted it that same evening, to about 22 degrees down ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]); rounds `tilt*` fly that view.

*2026-12-11 22:35-22:55, from the recorded flights of rounds cam2, cam3 and cam4 (the camera as mounted), problem F13; explains the misreads in [[projects/drone/findings/finding-143-with-the-camera-as-mounted-the|finding 143]].*

## What was found

With the feet in the picture the distance is right (mean error -0.05 to 0.00 m). All the misreading comes with the feet cut off, from three causes:

1. **The wearer turns side-on.** At the end of each leg they turn round; from the side they are about half as wide, so the width reads up to twice too far (1.4 m read 3.3 m and more).
2. **Their hands leave the picture.** The width is learned from behind with the hands in it, 0.59 m. With the picture cut above the hands only the shoulders show: 0.54 m at 1.8-2.5 m, 0.52 m nearer. That adds 0.2-0.3 m.
3. **The fallbacks used instead are worse.** When the head's row was usable, or the box was also cut at the side, the node did not ask the width at all; the head's row read 0.8 m too far, the cut box's height up to 3 m. The limit that should catch it (the ground at the picture's bottom edge) goes loose when braking lifts the nose 5 to 10 degrees.

## The fix

Three node settings, off by default: `range_cut_nearest` (with the feet cut off the width is always asked and the nearest reading wins), `range_cut_width_frac` 0.9 (the hands), and `range_cut_rate_m_s` 1.0 (a cut-off person cannot be farther from where they last were than 1 m/s allows; nearer is always believed). Tests: `cut_off_feet_take_the_width_into_account`, `a_cut_off_person_cannot_jump_away`.

Worked out on 16 recorded flights, frames with the feet cut off:

| | wearer nearer than 2.5 m (1,124): mean / 95% / worst | nearer than 1.8 m (360): mean / 95% |
|---|---|---|
| before | +0.45 / +1.40 / +3.05 m | +0.82 / +2.69 m |
| after | +0.01 / +0.51 / +1.27 m | +0.20 / +0.83 m |

**The settings were chosen on these same flights**, so this is not proof; round `grid1` (`tools/follow_places.py`) flies them. The 0.9 comes from the simulated figure; a real person's arms and sleeves may differ.

## First flights (round grid2, 7 flights, stopped)

The reading is right now (wearer nearer than 2.5 m: mean error -0.11 to +0.03 m) and all seven flights ran their 100 s, but **the follow got worse**: in band 43-54% against 72% for the three flights before the rules at the same place, too far 37-44% of the time, and no farther from the wearer at the nearest (0.91-1.64 m). The hands' share came in all at once when the feet went, so the range fell by a tenth between two frames and the drone braked. It is gradual now (none with the picture's edge under a fifth of the person's height, all of it above 0.45). Rounds `rules_*` compare the parts at one place before the grid is flown again.

## Record

- `node/src/control/target_geometry.cpp`, `node/src/main.cpp`; the recorded flights in WSL `~/node_logs/chain_20261210_cam2/`, `cam3/`, `cam4/` (cam4 also in `sim/flights/places/cam4_gps_off_compass/`).

## Leads to

[[projects/drone/problems/F13-the-level-camera-cuts-off-the-feet|F13]]: the flights, then the settings on by default if they pass.
