---
title: >-
  D20: The turned detector on the chip puts every box too high
category: projects
tags: [drone, problem, data]
node: problem
id: D20
area: data
status: found
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-20T18:01:27Z
updated: 2026-12-20T18:01:27Z
summary: >-
  The turned detector on the chip puts every box too high
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# D20: The turned detector on the chip puts every box too high

## Problem and evidence

In the first real follow ([[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]]) the boxes of the detector on the camera's chip have the right size and the right place across, but sit too high in every picture: about 40 pixels (of 1,280) for a wearer under 270 pixels tall, about 70 for a larger one. The box starts in the air over the head and ends at the shins.

**Cause:** the detector was turned for the sideways camera with `--plain-pad`, because the chip's converter cannot take the one-sided padding of the exact turn ([[projects/drone/plan/turned-detector|the turned detector]]). On 207 pictures of this flight, on the PC:

| Model | Shift up, wearer 150 to 270 px tall | Larger |
|---|---|---|
| stock, upright picture | 1 | 0 to 1 |
| turned exactly | 1 | 0 to 1 |
| **turned with plain padding, as on the chip** | **35** | **66 to 69** |

The tests before it asked whether the wearer was found (a box overlapping by 0.3 counts), not how exactly, so it was not seen. The simulated flights use the upright detector and do not have it.

What it does: 70 pixels are 4 degrees. The feet look farther and the drone lower than they are. The cut-outs for the shirt and torso checks come from the same boxes: on the drone camera's own pictures the wearer's back is refused on 44% with the chip's boxes, 25% with them moved down by 41 and 71 pixels, 19% with right boxes ([[projects/drone/findings/finding-281-with-the-boxes-the-drone-uses|finding 281]], another session's measurement).

## Fix

**(a) chosen by the owner, 2026-12-20**; being built by the session of the shirt recognizer as a setting that is off unless a config names it (`camera_box_shift`). Not on the drone, and to be switched on there only together with F27. (a) Take the shift out of the boxes on the Pi: known for each size, seconds to test on this flight; (b) a turn the converter takes without a shift. **Together with F27**: the boxes alone make the height worse (F27's table). Learned on half of this flight: 41 pixels for a wearer under 270 pixels tall, 71 over 310.

## Test and pass mark

1. This flight's pictures: middle shift under 5 pixels for every size.
2. The shirt answers on the same pictures with boxes as flown and corrected, side by side.
3. The simulated flights with the chip's shift put in, so that the simulator has what the drone has.

## History

- 2026-12-20: found in the first real follow.
- 2026-12-20, 14:05: the owner asked for way (a); test 2 answered ([[projects/drone/findings/finding-281-with-the-boxes-the-drone-uses|finding 281]]).
- 2026-12-20, from the session that builds it: the steps are 40 px up to about 290 px tall and 71 from 320, on both follows and the night flights; about 17 under 110 px, from the turned model on the PC only. With the feet out of the picture the raw box still ends about 70 px short of the edge, so the program takes the shins for feet in view; shifted, the box ends at the edge and counts as cut off. The "true" figures of findings 276 and 280 do not depend on this: they use the PC's boxes and leave out those at the edge.
- 2026-12-20: the owner to that session: nothing is loaded onto the drone, everything stays local.
- 2026-12-20, 14:20: **built** (git `86420c6`, by the session of the shirt recognizer): `camera_box_shift=100:17,130:36,200:39,285:41,325:71`, `node/src/vision/box_shift.hpp`, off unless a config names it; in no config, not in the package, not on the Pi. Fitted on flight 40, judged on 41: the box's middle -39 to +1 px up to 290 px tall, -72 to -1 over 320. From 290 to 320 px both steps occur and the table is off for some (middle +8, half -5 to +19): the chip does not say which grid a box came from. A box that ends within 12 px of the lower edge now counts as cut: 625 of 806 pictures with the feet below the picture (none before), 3 of 1,704 wrongly. The wearer's back refused: 44 to 27% (right boxes 19%). Test 1 passes except for 290 to 320 px.
- 2026-12-20: test 3 is flying (`box1_right`, `box1_chip`, `box1_moved`, 36 flights, `SIM_DETECTOR_TURNED=1`), with the planned lens and the right angle number: it says nothing about F27.
- 2026-12-20, about 15:20: switched on on the drone with F27, the owner's choice, for a real test. Back: save state `before-angle-fix-2026-12-20`.
- 2026-12-20, 15:13, test 3 half flown (the other session's early figures; Gazebo, first2's seeds, planned lens and right angle number, so nothing about F27): with the chip's fault and the table as on the drone (`box1_moved`) 6 good of 6, height 2.00 to 2.06 m in the middle, nearest 1.58 to 2.27 m, the wearer answered target 99.7%; right boxes (`box1_right`) 10 of 10, 1.95 to 2.14 m; the fault left alone (`box1_chip`) 3 of 6, 2.2 to 2.7 m up, as near as 1.37 m. The full result follows from that session.
- 2026-12-20, 15:44 ([[projects/drone/findings/finding-283-the-first-real-follow-with-the|finding 283]]): on the drone the shifted boxes agree with the PC's within about 1 px in the middle.
- 2026-12-20, 15:44, **test 3 passed, all 36 flights** (the other session's verdict; `tools/audit/results/2026-12-20/box_shift_flights.txt`; Gazebo, planned lens and right angle number): with the chip's fault and the table (`box1_moved`) 12 good of 12, the program's height from the picture +0.02 m off in the middle (90% within 0.10), distance 0.00 off, true height 2.03 m, distance 2.63; right boxes (`box1_right`) 12 of 12, 2.04 m, 2.65; the fault left alone (`box1_chip`) 7 of 12, believing itself 0.29 m lower than it was, flying at 2.31 m, the five not good too high or as near as 1.37 to 1.50 m. Shirt answers on the wearer 99.1% with the table, 96.9% without. With the real flight 42 (finding 283) the box shift is shown both ways.
- 2026-12-20: written up by the session of the shirt recognizer as [[projects/drone/findings/finding-284-the-box-shift-puts-the-chips|finding 284]] (git 1bdb75d): the real recordings, the Gazebo verdict, and what it does not cover (the lens angle, the 285 to 325 px band, the 17 px step on the chip's own boxes).
- 2026-12-21 ([[projects/drone/findings/finding-286-after-the-angle-fix-the-drone|finding 286]]): with the shift the program sees the feet out of the picture (28 to 31% of the time, before 0%), which brings in the weaker distances; it is right, and it exposed the follow's weakness under a level lens.
