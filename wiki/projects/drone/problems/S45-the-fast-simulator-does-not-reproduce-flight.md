---
title: >-
  S45: The fast simulator does not reproduce flight 1: 3.2 m back and 1.40 m up where flight 1 was truly 4.44 m and 1.85 m
category: projects
tags: [drone, problem, simulator]
node: problem
id: S45
area: simulator
status: found
track: software
found_in: R044
sources:
  - "conversation"
created: 2026-12-22T00:25:55Z
updated: 2026-12-22T00:25:55Z
summary: >-
  The fast simulator does not reproduce flight 1: 3.2 m back and 1.40 m up where flight 1 was truly 4.44 m and 1.85 m
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-22
---

# S45: The fast simulator does not reproduce flight 1: 3.2 m back and 1.40 m up where flight 1 was truly 4.44 m and 1.85 m

## Problem and evidence

## Fix

## Test and pass mark

## History

## Evidence (2026-12-21, 19:25)
The fast simulator as calibrated for flight 43 (`FAST_MOUNT` 1.0, `FAST_CUT_LO/HI` 0.10/0.40, `LIBRARY=torso3`, build fol7 with the drone's settings, 1,104 flights a setup, seeds 1-12) flew flight 1's setup: the program told the lens points 11.62 degrees down, 2.5 m asked, hold height 2.0 m, the 6 s search. It kept 3.22 m (middle) and 1.40 m up, and held the wearer 40% of the time. Flight 1 truly kept 4.44 m and 1.85 m (finding 276, finding 290, `data/flight-review-2026-12-20/real_follow_figures.json`). Both are off: the simulator follows closer and lower than the drone did with the same wrong lens angle.
The two other setups of the same run (3.2 m at 1.8 m; 4.0 m at 2.0 m, as the drone is now) are compared in F23's history; their comparison carries this gap.

## To look at
- Which height rule lowers the simulated drone to 1.4 m with the wrong lens angle, and whether the drone's own log of flight 1 shows that rule asking.
- Whether the Gazebo arm of the same setup (the hardware session's f1_* cases) reproduces 4.44 m and 1.85 m; if Gazebo does and the fast simulator does not, the gap is in the fast simulator's picture model.
