---
title: >-
  F11: The follow reads the wearer 0.3 m too close
category: projects
tags: [drone, problem, follow]
node: problem
id: F11
area: follow
status: found
track: software
found_in: 2026-12-11
sources:
  - "conversation"
created: 2026-12-12T01:23:13Z
updated: 2026-12-12T01:48:22Z
summary: >-
  The follow reads the wearer 0.3 m too close
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# F11: The follow reads the wearer 0.3 m too close

## Problem and evidence

At the Pi's speed the follow holds about 2.8-2.9 m on average where the goal is 2.5 m, with GPS as much as without. Against Gazebo's true poses (round gfn12, one flight each way) the node's distance was 0.27-0.30 m shorter than the true one. Its parts, measured on the frames ranged from the feet row:

- 0.12 m: the camera sits that far ahead of the point whose position PX4 reports, and the node used the camera's range as if measured from PX4's point.
- about 0.1 m: the camera height the node uses reads about 0.07-0.11 m low.
- under 0.1 m: not explained.

## Fix

`camera_ahead_of_body_m` (node setting, 0 by default): added to the camera's range before the follow uses it. The braking floor (`follow_brake_floor_m`, 1.3 m) was tuned with the old error in it, so it has to move with it (1.42 m). The low height is not corrected yet. On the real drone the value is the mount's measured distance.

## Test and pass mark

At the Pi's speed, with and without GPS: less time beyond 3.2 m than before, and the nearest approach still at or above the owner's mark of 1.0 m (the follow goal page).

## History

- 2026-12-11: found while looking for why the follow trails with GPS off (problem F9).
- 2026-12-11 ([[projects/drone/findings/finding-138-the-follow-stands-back-because-it|finding 138]]): the camera offset alone breaks the 1.0 m mark; with the braking floor moved too the gain is one or two points. Not adopted, the setting stays off. Left: the camera height's 0.1 m.
