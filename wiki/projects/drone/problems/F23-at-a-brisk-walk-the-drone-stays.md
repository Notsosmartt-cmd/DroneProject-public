---
title: >-
  F23: At a brisk walk the drone stays half a metre too far behind
category: projects
tags: [drone, problem, follow]
node: problem
id: F23
area: follow
status: found
track: software
found_in: R043
sources:
  - "conversation"
created: 2026-12-19T11:31:25Z
updated: 2026-12-19T11:31:25Z
summary: >-
  At 1.4 m/s the drone follows at 3.0 m instead of 2.5, on the PC and on the Pi alike: at the edge of too far (3.2 m from its middle), so the time too far is 4 to 14 s by chance.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# F23: At a brisk walk the drone stays half a metre too far behind

## Problem and evidence

A wearer who walks straight away at 1.4 m/s (`line_04`), once the drone has caught up, distance from the lens:

| | Distance kept | Wants |
|---|---|---|
| `line14`, `line16`, `line17`, `line18` (PC) | 3.02, 3.06, 3.03, 2.99 m | 1.42 to 1.45 m/s |
| `low_pi1`, `low_pi2` (real Pi) | 2.99, 2.99 m | 1.40, 1.41 m/s |
| for comparison: 0.8 m/s, PC and Pi | 2.63, 2.57 m | 0.88, 0.84 m/s |

From the drone's middle 3.0 m are 3.08, and too far begins at 3.2. So the longest time too far is 4.5 to 6.9 s on the PC and 13.6 and 12.8 s on the Pi ([[projects/drone/findings/finding-257-with-the-real-pi-in-control|finding 257]]), with the same distance kept.

A likely cause, to be checked: the braking room. Forward speed is kept to what still stops 1.3 m short of somebody who stops dead (2 m/s2, 0.5 s to react): at 3.0 m that allows 1.6 m/s, at 2.5 m only 1.2.

## Fix

Open. It pulls against [[projects/drone/problems/F22-in-turning-walks-the-drone-passes-less|F22]], where more braking room is what keeps the drone from passing close over the head.

## Test and pass mark

`line_04` ten times on the fast simulator and the real Pi's `pi_line_04`: too far for at most 10 s every time, and F22 no worse.

## History

- 2026-12-19, 08:18: the cause is the braking room. With 0.4 s to react instead of 0.5 the fast simulator has `line_04` good in 100% instead of 64% ([[projects/drone/findings/finding-259-stepping-aside-halves-the-near-approaches|finding 259]]). Being flown in Gazebo and on the real Pi.
- 2026-12-19, 08:35: Gazebo with 0.4 s, first torso classifier, none disturbed: `line21` 12 of 12, `low30` (crouches and walls) 8 of 8. The real Pi (`low_pi4`) flies with it now. In no settings file yet.
- 2026-12-19, 09:33: the real Pi with 0.4 s: `low_pi4` 3 of 3, `pi_line_04` too far for 3.6 s (6.8 s with 0.5). Flown and met in Gazebo, too; left: to put 0.4 into the drone's settings (the owner's word) and one set with the second torso classifier.
