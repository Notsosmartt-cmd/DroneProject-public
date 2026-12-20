---
title: >-
  F12: The heading drifts with GPS off
category: projects
tags: [drone, problem, follow]
node: problem
id: F12
area: follow
status: in-progress
track: software
found_in: 2026-12-11
sources:
  - "conversation"
created: 2026-12-12T01:23:14Z
updated: 2026-12-12T01:48:22Z
summary: >-
  The heading drifts with GPS off
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# F12: The heading drifts with GPS off

## Problem and evidence

With GPS fusion off and the ground-flow velocity on, PX4's heading was 7-15 degrees from the truth during the follow (round gfn12, one flight), against 0-2 degrees with GPS. PX4's own log: both flights start 5-7 degrees off while hovering; as the follow sets off GPS pulls that to under 2 degrees, while without GPS it jumped from 7 to 15 degrees and came back to about 7 over a minute. PX4 was learning the magnetic field in flight at the same time (its magnetometer mode 3D), and flagged nothing. Its position wandered 8.8 m at most, against 0.5 m.

The follow measures the wearer relative to the drone, so a steady heading error mostly cancels; a map does not (the boundary patrol, the fence).

## Fix

Not chosen. To try in simulation: the heading-only compass mode (`EKF2_MAG_TYPE` 1), and a larger stated noise for the ground-flow velocity, so that it pulls the heading less.

## Test and pass mark

Three flights with GPS off in which the heading stays within the 5-7 degrees it starts with, and no worse a follow.

## History

- 2026-12-11: found while looking for why the follow trails with GPS off (problem F9).
- 2026-12-11 ([[projects/drone/findings/finding-139-with-gps-off-a-heading-swing|finding 139]]): it does matter to the follow: 3 of the 7 flights whose heading swung past 20 degrees at set-off lost the wearer within 3 s. The two remedies are being flown (round gfn16).
- 2026-12-11 21:25 ([[projects/drone/findings/finding-140-two-settings-keep-the-heading-from|finding 140]]): both remedies kept the swing under 11 degrees in 5 of 5 flights; the compass setting is the better one. Next: ten full flights with it.
- 2026-12-11 23:20 ([[projects/drone/findings/finding-145-the-early-losses-are-the-tracker|finding 145]]): how the swing loses the wearer: the node shifts its boxes for a turn that did not happen, and the tracker gives the wearer a new number. Fixed in the tracker (off by default until flown).
- 2026-12-12 17:00, from the flights since the compass setting (GPS off, `EKF2_MAG_TYPE` 1): the heading is 8-9 degrees off on average and at most 10-12 at set-off at the chip's speed (7 flights), 8-21 at the Pi's slower one (3 flights); with GPS about 1 on average. So the mark (within the 5-7 degrees it starts with) is **not met**, but none of the 10 follows was lost. It is a steady offset more than a drift. It matters for the boundary patrol and the fence, not for the follow.
- 2026-12-20: most of the swing was the simulated compass, a quarter turn off when tilted ([[projects/drone/findings/finding-278-the-simulated-compass-read-a-quarter|finding 278]]). Put right, the largest error is 7 degrees in the middle of 12 flights without GPS (15 at most).
