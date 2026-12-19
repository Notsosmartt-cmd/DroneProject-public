---
title: >-
  S37: The simulated drone stands on a 20 cm square, the real one on its narrow body, so it never tips at take-off
category: projects
tags: [drone, problem, simulator]
node: problem
id: S37
area: simulator
status: found
track: software
found_in: bench tests 2026-12-19
sources:
  - "conversation"
created: 2026-12-19T22:18:26Z
updated: 2026-12-19T22:18:26Z
summary: >-
  The simulated drone stands on a 20 cm square, the real one on its narrow body, so it never tips at take-off
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# S37: The simulated drone stands on a 20 cm square, the real one on its narrow body, so it never tips at take-off

## Problem and evidence

In `sim/gazebo/variants/qav250_logs_turn06_trim/qav250/model.sdf` the box under the drone (`arms_collision`) is 20 cm by 20 cm. The real drone stands on its narrow body, about 4 cm wide by the photo from above of 2026-12-19 (a reading, not a measurement). On 2026-12-19 the real one leaned 10 to 22 degrees at the take-off and could not get up ([[projects/drone/problems/H17-the-first-automatic-take-off-tipped-onto|H17]]); with a dead front left motor the simulated one did not lean at all (`data/flight-review-2026-12-19/corners1.json`, case `fl_dead`).

## Fix

Give the box the real stance, from a measurement of the body's width and length where it touches the floor. Fly the take-off set again, and cases with one motor at 0, 50 and 80% of its lift.

## Test and pass mark

With a dead front left motor and the orders of H17 it leans left within 2 s of the motors' start, as the real one. With four good motors the take-off set passes as before.

## History

- 2026-12-19: found while looking for the cause of H17.
