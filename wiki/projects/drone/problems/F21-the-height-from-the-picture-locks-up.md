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
- 2026-12-18, 07:21: `low6` void (the PC), `low7` (first30): **6 of 8, not met** ([[projects/drone/findings/finding-239-the-drone-came-down-on-a|finding 239]]). The rule left the drone blind to its own sinking during a crouch, and after a gap held a standing wearer for not upright. Both are changed in `shirt_node_first31`; `low8` flies.
- 2026-12-18, 09:42: first31: `low8` **8 of 8, met**; `line8` **8 of 12, not met** (mark 11), so the rule stays off ([[projects/drone/findings/finding-239-the-drone-came-down-on-a|finding 239]]). One miss was the test's (the wearer left before the drone was up), one real: the rule waited a second after each gap before it took the picture's height again. `shirt_node_first32` waits 0.3 s; `low9`, `line9` and `walk34` fly.
- 2026-12-18, 12:06: first32: `low9` **8 of 8**, `line9` **12 of 12**, both met, all twenty flights steady at the first try. `walk34` stood at 5 of 6 when the PC stopped (walk_06 missed, as it does on the defaults, [[projects/drone/problems/F20-the-drone-comes-on-too-fast-when|F20]]); the other six fly on.
- 2026-12-18, 12:56: `walk34` (first32) **8 of 12, not met** (mark 10), so the rule stays off ([[projects/drone/findings/finding-239-the-drone-came-down-on-a|finding 239]]). In two flights the drone's own descent after a climb passed for sinking. `shirt_node_first33` leaves that out; `walk35`, `low10` and `line10` fly.
- 2026-12-18, 14:45: `walk35` (first33) **7 of 12, not met** (mark 10); 14 disturbed tries flown again, the twelve that count are steady. The rule stays off for walks with turns.
  - Missed: 4 (0.87 m over the head, mark 1.0), 6 (2.49 m up, 0.65 m over the head), 9 (too far for 10.3 s, mark 10), 11 (2.31 m up, mark 2.3), 12 (the wearer lost for good, too far for 26.5 s).
  - The same twelve walks with the rule: 8 and 7 of 12 (`walk34`, `walk35`). Without it: 11 and 10 (`walk17`, `walk29`, earlier builds). So the rule probably costs something in turns; 24 flights a side do not settle it, and flights of one build with the rule on and off have not been made. Cause of flight 12 not looked into yet.
  - `low10` and `line10` fly next all the same, as evidence for a first follow in a straight line. The gate for adopting the rule in general (all three sets) is not changed.
- 2026-12-18, 15:25: `low10` (first33) **5 of 8, not met**, one flight 0.73 m from the wearer ([[projects/drone/findings/finding-240-the-crouch-rule-flown-as-builds|finding 240]]). `line10` not flown. `shirt_node_first34` believes the width at once at a wall and keeps higher after a crouch. Next: `low11`, `line11`, then the walks with the rule on and off on one build (`walk36`, `walk37`).
- 2026-12-18, 17:29: `low11` (first34) **7 of 8, not met**; `line11` and the walks not flown ([[projects/drone/findings/finding-240-the-crouch-rule-flown-as-builds|finding 240]]). low_4's sinking was the test's fault (solid ground missing under the first crouch, put right); its loss of the wearer at a deep crouch is real: the drone rose 1.1 m unnoticed. Next: the wearer's shoulders for distance and height ([[projects/drone/findings/finding-242-shoulders-give-the-distance-and-a|finding 242]], replay only so far), with a pose model on the Pi, then a crouch set on the corrected ground.
- 2026-12-18, 18:28: a pose model finds the shoulders well enough on rendered people and fits on the Pi ([[projects/drone/findings/finding-244-a-pose-model-finds-the-shoulders|finding 244]]). Built into `shirt_node_first35`, off by default (`shoulder_model`). Two trial flights, then `low12` and `line12`.
- 2026-12-18, 19:48: with shoulders (first35) `low12` **6 of 8, not met** ([[projects/drone/findings/finding-245-recognised-by-place-the-wearer-lost|finding 245]]). Followed, the height held within 0.25 m; both misses sank after the lock let go of them in plain view behind a wall. first36 carries their trust over; `low13` and `line13` fly.
- 2026-12-18, 20:36: `low13` (first36) **5 of 8, not met** ([[projects/drone/findings/finding-246-one-choice-half-a-second-after|finding 246]]): the wearer's own old track set off the crossing rule, and the height in a crouch was chosen once and wrongly. Both changed in `shirt_node_first37`; `low14` and `line14` fly.
- 2026-12-18, 21:33: **`low14` (first37) 8 of 8, met** ([[projects/drone/findings/finding-246-one-choice-half-a-second-after|finding 246]]). `line14` flies; then `low15`, a second crouch and wall set never flown before, and `walk38`, the turning walks. The shoulders stay off on the drone until the line and the second set are met.
- 2026-12-18, 22:46: **`line14` (first37) 12 of 12, met** ([[projects/drone/findings/finding-246-one-choice-half-a-second-after|finding 246]]). Open before the shoulders go on the drone: `low15`, the second crouch and wall set.
- 2026-12-18, 23:17: **`low15` (first37), the second crouch and wall set, 8 of 8, met**: lowest 1.70 m, nearest 1.60 m. With `low14` (8 of 8) and `line14` (12 of 12; 12 of 12 again in slots) the marks for a straight-line follow are met in the simulator. The Pi has the program since 2026-12-19, 00:19; five flights with the real Pi in the loop (`low_pi1`) come next.
- 2026-12-19, 00:34: walks with turns are not: `walk38` 7 of 12, without the shoulders `walk39` 10 of 12 ([[projects/drone/findings/finding-249-in-turning-walks-the-shoulders-cost|finding 249]]). `walk40` flies the fix (first39).
- 2026-12-19, 00:52: `walk40` (first39) **9 of 12, not met** ([[projects/drone/findings/finding-249-in-turning-walks-the-shoulders-cost|finding 249]]). `line16`, `low16` and `low17` fly on first39 before it goes on the Pi.
- 2026-12-19, 01:43: on first39 `line16` 12 of 12, `low16` 8 of 8, `low17` **7 of 8, not met** ([[projects/drone/findings/finding-250-behind-a-wall-the-distance-jumps|finding 250]]): behind a wall the distance jumps to its top when the shoulders drop out. first40 flies, with a third wall set (`low20`). Nothing new goes on the Pi before that.
