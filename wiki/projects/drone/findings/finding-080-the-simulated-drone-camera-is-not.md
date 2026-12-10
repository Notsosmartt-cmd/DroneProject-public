---
title: >-
  Finding 80: The simulated drone camera is not the AI Camera, and the view angle, not the height, decides back views
category: projects
tags: [drone, finding, audit]
node: finding
id: 80
number: 80
status: recorded
when: 2026-12-09 21:40-21:55
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T06:06:33Z
summary: >-
  The simulated drone camera is not the AI Camera, and the view angle, not the height, decides back views
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 80: The simulated drone camera is not the AI Camera, and the view angle, not the height, decides back views

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

*Corrected 2026-12-10 by [[projects/drone/findings/finding-086-the-node-cut-the-classifiers-crop|finding 86]]: point (d), the Gazebo figure's back read as "not target", came from the node's crop, not from the figure's textures. The camera and view-angle points stand.*

## What was found

**The simulated drone camera is not the AI Camera, and the view angle, not the height, decides back views** (2026-12-09 21:40-21:55). (a) Gazebo's `x500_mono_cam` is level with a 99.7-degree lens (1280 x 960, fx 539.94 px; `node/config/sim.conf`, the world files); the AI Camera's published lens is 66.3 degrees, 4:3 (fx about 979 px at 1280 wide), which the renders use since version 3.2. So at a given distance the person in Gazebo is about 1.8 times smaller in pixels than the real camera would show (1.72 m at 9 m: about 103 px against 187), and a level AI Camera sees 26 degrees below the horizon against Gazebo's 42: at the follow's median 9.7 m with the camera 5.1 m above the feet (finding 79's export) the feet sit 27.7 degrees down, just out of a level AI Camera's frame, while the node's range estimate uses the box bottom (geometry, not flown). (b) Heights: phase 6 tracking holds 2.5 m (`sim.conf`, camera about 2.7 m), the follow test 5 m (`follow_test.sh`), the renders 2-13 m in four bands (version 3.2 crops' quartiles 3.6 / 5.8 / 8.8 m) with the camera aimed at the person; the difference is history, not a decision. (c) Version 3.2's 128 px classifier, five seeds, on 381 rendered test target crops (version 3.2 test and version 3.3 pilot test; `tools/audit/view_angle_scores.py`): top answer "target" 90-93% at 0-60 degrees from the front, 82% at 60-90, 72% at 90-120, 39% at 120-150 (41% "can't tell") and 9% at 150-180 (72% "can't tell"); by look-down angle to the chest no trend from -10 to 60 degrees in any view (fronts 85-99%, sides 71-84%, backs 18-34%; 6 crops above 60 degrees, worse). Side views under 80 px a side fall to 61%. So a sideways drift of 2-3 m at 9 m (13-19 degrees) leaves the view in the 150-180 band; it takes about 45 degrees round the person (6.4 m to the side at 9 m) to reach the 120-150 band and about 70 degrees (8.5 m) for a side view. (d) At matched size the Gazebo figure still reads worse than the renders: its back at 6-10 m (boxes about 95-160 px) is "not target" 62-85% (finding 79) against 20-27% for rendered backs of 80-170 px, so the lens alone does not explain the gap. The figure's colours are baked into one 1024 px image for the whole body, with the shirt cut into many small islands on black padding (`sim/gazebo/models/actor_shirt/meshes/actor_shirt_colour.png`), and the worlds run were the plain-shape look. Outputs: `tools/audit/results/2026-12-09/view_angle_v32_128.txt` and `.json`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 80 | Camera lens and heights, sim against renders; classifier by view and look-down angle | Gazebo lens 99.7 degrees against the AI Camera's 66.3 (person about 1.8 times smaller); rendered targets read 90-93% front, 72% at 90-120, 39% at 120-150, 9% at 150-180 degrees; no look-down trend to 60 degrees | 2026-12-09 21:40-21:55 | `results/2026-12-09/view_angle_v32_128.txt` | the simulation's camera; a confirm manoeuvre (candidate 8); the Gazebo figure test |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
