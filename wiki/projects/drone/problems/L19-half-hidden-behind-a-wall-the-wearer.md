---
title: >-
  L19: Half hidden behind a wall the wearer is let go of after 20 seconds in plain view
category: projects
tags: [drone, problem, lock]
node: problem
id: L19
area: lock
status: in-progress
track: software
found_in: R041
sources:
  - "conversation"
created: 2026-12-19T02:49:09Z
updated: 2026-12-19T09:09:23Z
summary: >-
  Half hidden behind a wall the wearer is let go of after 20 seconds in plain view
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# L19: Half hidden behind a wall the wearer is let go of after 20 seconds in plain view

## Problem and evidence

A wearer with their back to the drone, the legs behind a 1.2 m wall, was let go of after 20 s in plain view (`low14` flight 7, 2026-12-18, `shirt_node_first37`). They had been taken by place with trust 12 ([[projects/drone/findings/finding-245-recognised-by-place-the-wearer-lost|finding 245]]); the shirt check then said "can't tell" 0.56 to 0.84 and "not target" 0.11 to 0.36 against "target" 0.08, and 0.57 at the end, so the evidence ran down to -6. The drone looked right round and had them back after 10.6 s; meanwhile the autopilot's height slipped, and it stood at 2.85 m when it found them.

The same in `low12p` flight 7 (16 s) and, before the trust was carried on, in `low12` flights 7 and 8.

## Fix

Not decided. One candidate: while the shoulders say that a good part of the person is hidden (the box far shorter than five times the shoulder width), a "not target" that leans on the cut figure counts for less. It also holds a stranger for longer, so it has to be judged on the real clips as well as in flight.

## Test and pass mark

To be written before anything is changed: the wall flights of `low14` and `low15` with nobody let go of in view, and on the real clips no more seconds on strangers than today.

## History

- 2026-12-18, 21:50: found in `low14`. The program is not changed while `line14`, `low15` and `walk38` fly on first37.
- 2026-12-18, 21:50: the candidate tried offline on the recorded answers of the flights with shoulders (`low12p` to `low14`, the first of `line14`; crossing alarms left out). Box height over shoulder width, feet in the picture: 4.96 in the middle before the wearer was first taken by place (5 to 95%: 2.89 to 5.43, crouches included), 2.99 after it, behind the walls (1.73 to 3.74). Of 14 times taken by place one was let go of in view; with a "not target" counting half while the ratio is under 3.8, none. One case, and nothing yet on what it costs with strangers: that needs the real clips.
- 2026-12-19, 02:48: two more on first40, both in `low20`. They began with the tracker: the box two thirds shorter from one picture to the next got a new number, and with it less trust or none ([[projects/drone/findings/finding-254-a-wall-that-hides-the-legs|finding 254]]). A rule for that is built (first41); how fast the trust runs out is still open.
- 2026-12-19, 03:20: the second half built (first42, `identity_part_against`): for the person followed, an answer against them counts a quarter while their box is less than 1.75 times as high as wide. Chosen on the fast simulator ([[projects/drone/problems/S36-every-idea-waits-for-flights-in-real|S36]]), `low20`, 96 flights each, with the tracker's rule on: weight 1 gives 92%, 0.5 gives 96%, 0.25 gives 100%. On `low22`, walls never flown before, both rules together: 71% to 100% (80 flights each). Crouches 94% to 99%, straight line 95% before and after. What it costs with a stranger who is half hidden is not measured on the real clips yet.
- 2026-12-19, 05:48: the rules flown with the old torso classifier named: `low24` 8 of 8, `low25` 7 of 8, not met. The miss began with two boxes for one person in one picture ([[projects/drone/findings/finding-256-behind-walls-the-fix-holds-in|finding 256]]).
- 2026-12-19, 06:52: with one person found twice taken for one (first44): `low28` 8 of 8, `low29` (high walls never flown) 8 of 8, old torso classifier. Left: what the rules cost with strangers on the real clips.
