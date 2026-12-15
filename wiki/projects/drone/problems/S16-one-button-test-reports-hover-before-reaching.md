---
title: >-
  S16: One button test reports hover before reaching height
category: projects
tags: [drone, problem, simulator]
node: problem
id: S16
area: simulator
status: done
track: software
found_in: SecondManualFlight
sources:
  - "conversation"
  - "tools/one_button/one_button_test.py"
created: 2026-12-12T19:01:21Z
updated: 2026-12-12T21:09:27Z
summary: >-
  Hold starts below the target height. Test a stable dwell and prevent follow commands after a failed hover or lock check.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# S16: One button test reports hover before reaching height

## Problem and evidence

In `sim/flights/one_button/t1/normal_1/events.csv`, the test reports hovering at estimated 1.38 m. The 2 m case entered Hold at 1.18 m ground truth and exceeded 1.8 m three seconds later per `scores.json`. In `tools/one_button/one_button_test.py`, fly_up checks only armed and Hold. The follow branch ignores failure and engage requests Follow even after a lock timeout. This describes the test harness. The real logs in [[projects/drone/findings/finding-160-secondmanualflight-lifted-before-a-throttle-drop|finding 160]] also show why a landed flag alone is insufficient.

## Fix

Use fresh valid position, height error, vertical and horizontal speed, attitude and health held within bounds over a dwell period. Stop progression on failure or stale data. Keep detection and motion authorization separate. Keep simulator truth for independent scoring.

## Options from research

Require valid local position before takeoff. See [[references/secondmanualflight-px4-mode-requirements|PX4 mode requirements]].

## Test and pass mark

Replay the early Hold, invalid localization, stale samples, timeout and lost lock in simulation. Require no early ready event and no follow command after failed readiness or missing lock. Verify a stable nominal case reaches ready. Count startup failures separately.

## History

- 2026-12-12 16:15 — Fixed. `tools/one_button/ready.py`: armed, in Hold, and 2 s without a break within 0.2 m of the height, under 0.2 m/s up or down, under 0.25 m/s and 0.3 m sideways, tilted under 10 degrees, messages under 0.5 s old. Its own cases pass (early Hold, never reaching the height, no or invalid position, stale messages, drift, leaning). The test ends on a failed hover or a missing lock and never asks for Follow then. Flown: without GPS it stops ("no steady hover: not armed"); three full flights reach ready at 1.9 m, 4-5 s after PX4's Hold. Not covered: motor saturation, and a position estimate that is wrong but steady (scored afterwards against the true position).

- 2026-12-12 — [[projects/drone/plan/second-flight-checks|Simulation cases and test criteria]] recorded. Check the armed Hold predicate at line 161, lock handling at 231 and follow branch at 305 in the test harness. Implementation and verification remain open.

- 2026-12-12 — Recorded during SecondManualFlight review while the one-button test suite was active. No test code changed.
