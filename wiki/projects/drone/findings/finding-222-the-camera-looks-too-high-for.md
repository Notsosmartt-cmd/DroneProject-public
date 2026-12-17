---
title: >-
  Finding 222: The camera looks too high for the close follow, and the distance can be carried on without the feet
category: projects
tags: [drone, finding, audit]
node: finding
id: 222
number: 222
status: recorded
sources:
  - "conversation"
created: 2026-12-17T00:39:30Z
updated: 2026-12-17T00:39:30Z
summary: >-
  The camera looks too high for the close follow, and the distance can be carried on without the feet
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 222: The camera looks too high for the close follow, and the distance can be carried on without the feet

## What was found

The owner asked why a camera tilted 10 degrees further down flies better, and whether the program can make up for it: the mount cannot be changed any more.

**Why.** With the camera as mounted the feet leave the picture inside the range the drone is to hold. 36,230 pictures of `walk4`, `walk5`, `pi5` (22 degrees on the frame) and 46,190 of `walk6`, `walk7`, `pi6`, `pi7` (32):

| True distance | Feet out of the picture, 22 | 32 |
|---|---|---|
| 1.8 to 2.1 m | 90% | 77% |
| 2.1 to 2.5 m | **71%** | 12% |
| 2.5 to 3.2 m | 15% | 1% |

Standing still they would go at 2.0 m; braking lifts the nose by 3 to 5 degrees and the camera with it, and they go at 2.3 to 2.45.

**What was wrong in the program.** Without the feet it took the nearest of three guesses: the head's row, the cut box's height, the width. The lens is only about 0.3 m above the head, so 0.1 m of height error is over half a metre of distance, and the height is off by 0.13 m in the middle and 0.3 m at worst. The nearest guess is also the most wrong one. It read over 0.4 m short in 29% of these pictures, and the drone climbed from a wearer who stood still. It did not use what it knew best: where they had been a moment before, and how it had flown itself since.

**The change** (`node/src/control/carried_range.hpp`, `range_carry`): the place is carried on from the last picture with the feet, with the walk they had, corrected softly by the width in the picture (learned while the feet show), and held to no farther than the ground at the bottom edge. The head's row is left out. Worked out again on the recordings, against the true distance:

| Feet out of the picture, camera as mounted | Before | Carried on |
|---|---|---|
| Half of the readings within | 0.29 m | 0.16 m |
| 90% within | 0.75 m | 0.46 m |
| Over 0.4 m short | 29% | 11% |
| Over 0.4 m long | 6% | 4% |
| Middle error, wearer at 1.0 to 1.6 m | 0.43 to 0.66 m long | 0.05 m |

The settings were chosen on `walk4` and `walk5` and held on `pi5` and `hand6`. For comparison, the old way with the camera at 32 degrees: 25% over 0.4 m short.

Limits: the simulated figure's box is steadier in width than a real person's, and the figure is 1.72 m tall, the wearer 1.80. With 1.80 m the old head guess was switched off by its own limit (lens less than 0.3 m above the head), so the drone would have flown another rule than the simulator did. The new way is the same for both.

**How much the tilt itself gains is not settled.** `walk6` at 32 degrees passed 7 of 12 against 5 at 22 (`walk5`), one set a side; the second set at 32 degrees, `walk7`, was disturbed by the PC ([[projects/drone/findings/finding-221-with-a-wearer-who-walks-the|finding 221]]). The table of the feet does not depend on that.

## Record

`sim/flights/takeoff/` (sets above); build `shirt_node_first12`, 991 checks, also on the Pi. Flights with it: `walk8`, `pi8`, `cross_first12`, `norm_first12`; results in [[projects/drone/findings/finding-221-with-a-wearer-who-walks-the|finding 221]].

## Leads to

[[projects/drone/problems/F18-in-the-hover-the-camera-looks-12|F18]], [[projects/drone/findings/finding-221-with-a-wearer-who-walks-the|finding 221]]
