---
title: >-
  The follow goal: one close distance
category: projects
tags: [drone, plan]
node: plan
id: follow-goal
status: current
sources:
  - "conversation:2026-12-09"
  - "local: sim/flight_profile.json"
created: 2026-12-10T04:07:31Z
updated: 2026-12-10T04:07:31Z
summary: >-
  The owner's goal for the follow: one close distance, about 2 to 2.5 m behind the wearer at about 2 m up, set once and not changed from flight to flight; close because the later checkpoints follow among trees.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# The follow goal: one close distance

**Status:** current (it replaces the 9 m follow of the roadmap's Stage 5 as the aim). Back to the [[projects/drone/drone-project-overview|project hub]].

## The decision (the owner, 2026-12-09)

- The drone follows **close**: about 2 to 2.5 m behind the wearer, at about 2 m up.
- **One distance, set once.** It is not changed from flight to flight, so the camera's tilt, the limits and the range estimate are set up for it once.
- **Why close:** the later checkpoints follow among trees, where trunks and branches come between a far drone and the wearer.
- A range of camera heights in the training stills is fine and stays.
- **2.5 m behind at 2 m up is kept (the owner, 2026-12-10)**, knowing that a person who stops dead leaves the drone about 1 m away at the closest (round R006); the mark for the closest approach is 1.0 m.

- **The closest approach is no hard rule (the owner, 2026-12-16):** coming nearer than 1 m is no fault in itself, as long as the drone has the correction it needs to get back into the range. So flights are judged by how long they stay out of it: back within 5 s after being too near (under 1.8 m) and within 10 s after being too far (over 3.2 m). Ordinary follows take about 1 s and up to 8.5 s. What still fails a flight is a place where it could touch the wearer (within 0.5 m over the ground and under 0.3 m over the head). First used in `tools/one_button/cases/walk1.json`; results judged before keep their marks.

## Where it is set

`sim/flight_profile.json` (the camera, the hover height and the follow distance for the simulator, the node and the tools; `python -I tools/flight_profile.py --show`). The other distances in that file (9, 6, 4 and 3 m) are test points for the simulator only: they show where the follow holds and where it breaks.

## Where it stands

- The working distance in the profile is **2.5 m behind at 2 m up** (the owner's try). At 2 m up the feet stay in the picture there even when the drone brakes; at 2 m behind they do not. **That holds for the assumed tilted camera only; the one on the drone is level and cuts the feet off at 2.5 m** ([[projects/drone/problems/F13-the-level-camera-cuts-off-the-feet|F13]], 2026-12-11).
- [[projects/drone/rounds/R003-follow-distances-from-9-m-to-2|R003]]: with the follow as it was, 6 m behind passes, 4 m nearly, 3 m and 2 m fail because nothing protects the gap when the person stops.
- [[projects/drone/rounds/R004-close-follow-at-2-5-m-behind-and|R004]]: with the gap protected, at 2.5 m behind the drone stays 1.3-1.5 m away at the nearest (0.5 m before) and the runs last; the distance is in its band 65% of the time against a mark of 90%. At 2 m behind the nearest approach is still 0.9-1.0 m.

## What it needs

- The gap protected when the person stops: [[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]]
- Turning fast enough for a person walking across close in: [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]]
- A height the drone can trust near head height: [[projects/drone/problems/F4-at-2-m-up-the-height-rests|F4]]
- The camera tilted about 25 degrees down, and its real lens and tilt measured: [[projects/drone/problems/F6-the-cameras-lens-its-tilt-and-the|F6]], [[projects/drone/problems/H5-the-camera-is-not-here-and-its|H5]]
- Prop guards and the drone's weight: [[projects/drone/problems/F7-bare-props-close-to-the-wearer|F7]], [[projects/drone/problems/H2-esc-rating-weights-and-hover-time-are|H2]]
- Training stills of a person this close: [[projects/drone/problems/C13-near-views-for-the-follow-goal|C13]]
- Limits tuned for the close distance: [[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]]

## Background

- How others hold distance and height, with sources: [[references/drone-close-follow-height-and-distance-research|the close-follow research page]].
- Camera distance in the training data, tracked for every data version: [[projects/drone/plan/data-camera-distance|the page]].

**The owner, 2026-12-17: the walking flights are judged on recovery, not on the share of time in range** (back within 5 s after too near and within 10 s after too far, at least 1.0 m over the head whenever the wearer passes under, never able to touch, still following; [[projects/drone/findings/finding-221-with-a-wearer-who-walks-the|finding 221]]). The share in range is still reported.
