---
title: >-
  L18: A wearer standing with their back to the drone at the take-off is never locked
category: projects
tags: [drone, problem, lock]
node: problem
id: L18
area: lock
status: done
track: software
found_in: R041
sources:
  - "conversation"
created: 2026-12-17T16:57:13Z
updated: 2026-12-19T08:25:33Z
summary: >-
  A wearer standing with their back to the drone at the take-off is never locked
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# L18: A wearer standing with their back to the drone at the take-off is never locked

## Problem and evidence

Found 2026-12-17 in the straight-line set line2 (`tools/one_button/cases/line2.json`, `sim/flights/takeoff/line2/`): the wearer stood 6 m ahead of the nose with their back to the drone through the take-off. In 8 of 12 flights the node formed a track on them but the shirt check said "can't tell" all along (evidence about -0.2), so the lock never formed; the drone held for 45 s and gave up. Nobody else was nearer. The four that locked had the wearer a little to one side. This is the back-view gap of the classifier ([[projects/drone/problems/C29-the-plain-stills-never-show-the-wearer|C29]]) at the one moment where nothing has been seen from the front yet.

On the flight card the wearer stands facing the drone, so the first real flight does not meet it. A wearer who turns away before the lock does.

## Fix

Not chosen. Candidates: data version 3.7's back views (C29, row 1); or, at the take-off only, taking the one person in view within a few metres of where the pilot stands after a set time. To be weighed with the other found problems.

## Test and pass mark

line2 as flown (backs to the drone): the wearer locked in 12 of 12.

## History

- 2026-12-17, 11:57: found in line2 ([[projects/drone/findings/finding-237-the-straight-line-follow-and-the|finding 237]]); line3 flies the set again with the wearer facing the drone, as on the flight card.
- 2026-12-17, 13:05: line3, the wearer facing the drone: seen on the ground before the press in 12 of 12, against 4 of 12 with their back to it. The flight card already has them facing it; the back view itself stays open here (data version 3.7's back views, C29).
- 2026-12-19, 03:24: solved in the simulator by the torso classifier trained again ([[projects/drone/rounds/R043-the-classifiers-for-the-drone-the-new|R043]], [[projects/drone/findings/finding-255-the-new-torso-classifier-locks-a|finding 255]]): with their back to the drone until they walk the wearer is locked in 12 of 12, with today's in 7. On the drone it holds once that classifier is in its settings.
