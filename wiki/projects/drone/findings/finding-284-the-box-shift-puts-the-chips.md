---
title: >-
  Finding 284: The box shift puts the chip's boxes where the person is, and the drone flies with it as with right boxes
category: projects
tags: [drone, finding, audit]
node: finding
id: 284
number: 284
status: recorded
sources:
  - "conversation"
created: 2026-12-20T20:58:13Z
updated: 2026-12-20T20:58:13Z
summary: >-
  camera_box_shift (100:17,130:36,200:39,285:41,325:71, built 2026-12-20, commit 86420c6) moves the chip's boxes down by the grid they come from: on the real recordings the box's middle from 40 to 74 px too high to within 3 px, feet below the picture recognised in 625 of 806 pictures (0 before), the wearer's back refused 27% instead of 44%; in Gazebo with the chip's fault 12 good of 12, as with right boxes, against 7 of 12 uncorrected
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# Finding 284: The box shift puts the chip's boxes where the person is, and the drone flies with it as with right boxes

*2026-12-20, 14:03 to 15:44. The owner: "Build the box shift", then "dont load anything onto the drone keep everything local" (to this session). Built and tested here on the PC; it went onto the drone at about 15:20 by the owner's later choice through another session, together with the lens angle ([[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]]). Problem [[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]].*

## What was found

**1. The fault comes in three steps, one for each grid the detector's boxes come from.** The detector was turned for the sideways camera with plain padding; every layer that halves the picture then starts one pixel off, and the shifts add up through the halvings. The drone's logged boxes against the stock detector on the same pictures (`box_shift_fit.py`), and the turned model on the PC for small people (`box_shift_small.py`):

| Box height, px of 1280 | Too high by | From |
|---|---|---|
| under about 110 | 15 to 17 | PC only: no person that small in the flights |
| about 130 to 285 | 32 to 41 | flights 40 and 41, night clips; PC 32 to 34 |
| about 325 and more | 67 to 75 | the same |
| 285 to 325 | either, by the grid | the chip does not say which |

Size and place across are right (within 1 px; height x1.00).

**2. The correction** (`node/src/vision/box_shift.hpp`, setting `camera_box_shift`, off unless named): the box moved down by a table over its height, a line in between; a box begun at the top edge keeps its top; a box ending within 12 px of the bottom edge is put at it. Fitted on flight 40, judged on flight 41 and the night clips (`box_shift_check.py`):

| Box's middle against the right one, middle px (half within) | Flight 40, as flown / moved | Flight 41 | Night (nolift) |
|---|---|---|---|
| up to 290 px tall | -41 (-45 to -37) / -0 (-4 to +3) | -39 / +1 (-3 to +5) | |
| 290 to 320 px | -47 / -1 (-23 to +11) | -41 / +8 (-5 to +19) | |
| over 320 px | -71 (-76 to -67) / +0 (-5 to +4) | -72 / -1 (-6 to +3) | -74 / -3 |

- **Feet below the picture.** As flown, none of 806 such boxes reached the lower edge: they ended 70 px short, and the program took the shins for feet in view. Moved, 625 do; of 1,704 boxes with the feet well inside, 3 are wrongly put at the edge.
- **Shirt answers** (the labelled crops of [[projects/drone/findings/finding-281-with-the-boxes-the-drone-uses|finding 281]]): the wearer's back answered "not target" 44% with the drone's boxes, **27%** moved, 19% with right boxes; all views 13, 9, 7%.

**3. In flight, Gazebo** (marks written before the first flight, `box_shift_marks.txt`; first2's twelve flights and seeds, the corrected compass, build `shirt_node_boxshift`; the chip's fault put in by the real turned model, `SIM_DETECTOR_TURNED=1`; all 36 steady):

| Set | Good | Height from the picture, off by | Height held by, off by | Distance followed by, off by | True height | Answers on the followed person, target |
|---|---|---|---|---|---|---|
| right boxes | 12 of 12 | +0.02 m | -0.04 | +0.00 | 2.04 m | 99.2% |
| **the chip's fault** | **7 of 12** | **-0.23** | **-0.29** | +0.10 | **2.31** (each flight 2.19 to 2.60) | 96.9% |
| **the fault, moved** | **12 of 12** | +0.02 | -0.03 | -0.00 | 2.03 | 99.1% |

Both marks met: the moved set as good as right boxes, its errors theirs. The fault alone makes the program think itself lower than it is, so it climbs; the five flights not good flew too high or came to 1.37 to 1.50 m of the wearer.

## What this does not show

- **The lens angle:** these flights have the planned lens with the right number. With the real lens and the number of 0.98 (F27) the two go together; the other session's fast-simulator and replay work covers that.
- The middle step's place: between 285 and 325 px a box is off by 10 to 20 px for part of the boxes.
- The smallest step (17 px) on the chip's own boxes.
- The real follow with it: [[projects/drone/findings/finding-283-the-first-real-follow-with-the|finding 283]] (the other session's).

## Record

`node/src/vision/box_shift.hpp`, `pipeline.cpp`, tests in `node/tests/test_main.cpp` (1,504 checks pass), `tools/sim_detector/server.py` (`SIM_DETECTOR_TURNED`); `tools/audit/box_shift_fit.py`, `box_shift_small.py`, `box_shift_check.py`, `believed_and_true.py`; `tools/audit/results/2026-12-20/box_shift_check.txt`, `box_shift_answers.txt`, `box_shift_marks.txt`, `box_shift_flights.txt`; cases `box1_right`, `box1_chip`, `box1_moved`. Commits 86420c6 and this one.

## Leads to

[[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]]: ways (a) built and checked. Way (b), a turn the converter takes without a shift, would remove the 285 to 325 px band.
