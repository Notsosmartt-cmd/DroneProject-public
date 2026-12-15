---
title: >-
  S7: The QAV250 model is built from estimates
category: projects
tags: [drone, problem, simulator]
node: problem
id: S7
area: simulator
status: open
lane: bench or field, then Gazebo
track: software
blocked_by: ""
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-15T15:49:20Z
summary: >-
  The QAV250 model is built from estimates (0.73 kg, hover 0.598); the chain flies the x500 (2 kg, 500 mm)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# S7: The QAV250 model is built from estimates

**Status:** open · **Area:** simulator · **Tested first in:** Gazebo, against the saved flight logs · **Who:** software (an agent can close it)

## Problem and evidence

The QAV250 model is built from estimates (0.73 kg, hover 0.598); the chain flies the x500 (2 kg, 500 mm).

Since 2026-12-15 there is something to fit it to. Flights 13 to 34 give the push of the motors per kilogram against the motor command and the battery's voltage, the forward tilt of the thrust and the battery's resistance ([[projects/drone/findings/finding-190-hover-throttle-follows-the-battery-voltage|finding 190]]). The model fitted to flight 13 ([[projects/drone/findings/finding-185-cross-flight-gazebo-model-and-altitude|finding 185]]) hovers at one command at any voltage and matches that flight only. Both models answer a torque command more sharply than the logs suggest ([[projects/drone/findings/finding-194-the-simulated-qav250-turns-more-sharply|finding 194]]).

## Fix

Refit the model to the law of finding 190: thrust that follows the command times the voltage, a battery that sags with the current (about 65 milliohm), the rotors tilted 10.5 degrees forward. The mass stays the estimate of 0.73 kg; the law is per kilogram, so the hover and the climb do not depend on it. Then make it the chain's drone.

The first plan (weigh the drone, log a hover) is the owner's to drop or keep; the owner said on 2026-12-15 that the logs and videos are the measurement.

## Test and pass mark

1. Simulated hover command within 5% of the logged law at 12.0, 11.0 and 10.2 V (0.52, 0.56, 0.61).
2. Fitted without flights 30 and 34, the model replays their motor commands and gives their push to within 1 m/s2 rms.
3. The torque response cannot be fixed from the logs: the take-off tests are flown at 0.3, 0.6 and 1.0 of the present model's.

## History

- Entered 2026-12-09 from the roadmap's register (state then: waits on the drone).

- 2026-12-15: no longer waits for H2. The owner: no more hardware tests or flights before the automatic take-off; the flight logs and videos are enough to copy the drone. Evidence and a new test written in from findings 190 and 194.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
