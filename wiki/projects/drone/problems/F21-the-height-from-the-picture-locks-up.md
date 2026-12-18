---
title: >-
  F21: The height from the picture locks up when the barometer sinks during the search
category: projects
tags: [drone, problem, follow]
node: problem
id: F21
area: follow
status: in-progress
track: software
found_in: F20
sources:
  - "conversation"
created: 2026-12-17T02:42:14Z
updated: 2026-12-17T02:42:14Z
summary: >-
  The height from the picture locks up when the barometer sinks during the search
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# F21: The height from the picture locks up when the barometer sinks during the search

## Problem and evidence

`walk9`, flight 1, the plain circle: the autopilot's height fell by over a metre while the drone looked round for the wearer. From then on every picture said "higher than believed" by more than 0.6 m, and such pictures were left out for good, so as never to come down on somebody who crouches or is half hidden. Feet and head then gave two different distances, none was used (81% of the time), and the drone hung at 2.9 m for 80 s, 7% in range. The same in part in `walk5` flight 11 (31%) and `walk6` flight 9 (23%).

The picture itself was right: in 14 flights its height is 0.06 m low in the middle, and within about 0.3 m at the worst 5%.

## Fix

"Higher" is taken after 2 s of it, but only from pictures in which the wearer's learned width gives the same distance as their height (within 20%). Somebody crouching or half hidden is short but as wide as ever, so they do not pass. `visual_height_up_by_width`, `node/src/control/altitude_hold.*`.

On the recordings the width agrees in 71 to 98% of the whole pictures, and never with a height over 0.5 m too high.

## Test and pass mark

`walk10`: no flight with more than 15% of the following time without a distance. A crouching and a half-hidden wearer in the simulator before it goes on the drone: the drone must not come down.

## History

- Found and built 2026-12-16 (`shirt_node_first14`, 1,006 checks).
- 2026-12-18: **the crouching wearer failed** ([[projects/drone/findings/finding-239-the-drone-came-down-on-a|finding 239]]): the drone came down to 1.41 and 1.38 m, mark 1.6. The rule above stands, but small steps passed it by. A further rule is built, `visual_height_upright`, off until `low2`, `line5` and `walk30` are flown. **No real follow before this is settled.**
- 2026-12-18, 04:25: `low1` in full: **2 of 8** ([[projects/drone/findings/finding-239-the-drone-came-down-on-a|finding 239]]). Besides the crouch, a wall that hid the wearer's legs brought the drone over them, 0.04 m away and 0.16 m over the head. Both halves of the rule fly in `low3`.
- 2026-12-18, 05:30: **the crouch flights were a fault of the test**, not of the drone ([[projects/drone/findings/finding-239-the-drone-came-down-on-a|finding 239]]): the simulator's ground is half see-through and the sunken wearer's legs stayed in the picture. The wall flights stand. The crouch is flown again over ground that hides the legs.
- 2026-12-18, 05:54: the crouch over solid ground, today's defaults (`low5`): **0 of 4**, down to 1.15 m and within 0.80 m. The fault is real; the legs were checked to be hidden. The rule flies next (`low6`).
