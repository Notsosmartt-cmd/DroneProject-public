---
title: >-
  Finding 134: Estimated QAV250 model held a steady hover on the QAV250 gains
category: projects
tags: [drone, finding, audit]
node: finding
id: 134
number: 134
status: recorded
sources:
  - "conversation"
created: 2026-12-11T20:31:21Z
updated: 2026-12-11T20:31:21Z
summary: >-
  Estimated QAV250 model held a steady hover on the QAV250 gains
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 134: Estimated QAV250 model held a steady hover on the QAV250 gains

## What was found

Two simulated QAV250 flights on December 11 took off to 5 m, hovered for 30 s, flew a 5 m square and landed disarmed using the estimated model and `qav250.params` gain set. The second run measured roll/pitch body-rate RMS of 0.25/0.21 degrees per second, roll/pitch standard deviation 0.12/0.09 degrees, mean hover thrust setpoint 0.597 and highest motor command 0.649 in the square. Corners were reached within 0.04 m; real-time factor was 1.000, with lowest reported 0.982. The first flight had roll/pitch body-rate RMS 0.29/0.26 degrees per second. Its simulator timing could not be measured because the test wrapper omitted `GZ_PARTITION` on that run.

The earlier comparison in `docs/SIM_SETUP.md` reported 89.4 degrees per second roll RMS using generic x500 gains, versus 0.24 degrees per second on QAV250 gains. The first two flights recorded here repeated only the QAV250 gain case. The model's mass, thrust, inertia and motor lag are estimates. This result is not proof of real-aircraft stability or evidence to copy gains to the physical drone. ^[inferred]

An additional simulated flight applied the first real flight log's roll, pitch and yaw rate P/I/D values and hover-thrust parameter to the same estimated QAV250 model. It took off, completed the square and landed, but hover body-rate RMS was 88.35 degrees/s roll and 12.16 pitch, compared with 0.25 and 0.21 in the earlier QAV250-gain run; highest square motor command was 0.998 versus 0.649. The two gain sets and hover parameter differ in several values together, so no individual value is isolated. This strengthens the simulated tuning lead but does not prove the physical drone had the same oscillation, nor prove its flight root cause. Parameters were changed only in SITL and restored afterward.

A follow-up kept the flight-log rate-gain and hover-thrust values but changed only simulated `MC_ROLLRATE_P` from 0.15 to 0.076. Hover roll/pitch RMS was 0.24/0.20 degrees/s and the square's maximum motor command was 0.650, versus 88.35/12.16 degrees/s and 0.998 in the preceding simulation. This isolates one model parameter under this scenario; other axes may be dynamically coupled and physical behavior is unknown. The simulator settings were restored, and no physical flight gain was modified.

## Record

- Repeat flight ULog: `data/first-flight-review/qav250-sim-2026-12-11-202924.ulg`; full summary: `data/first-flight-review/qav250-simulation-review.txt`.
- First-flight gain-set test ULog: `data/first-flight-review/qav250-sim-real-flight-gains.ulg`; summary: `data/first-flight-review/qav250-simulation-review_flight_gains.txt`.
- Roll P only comparison: `data/first-flight-review/qav250-sim-roll-p-only.ulg`; summary: `data/first-flight-review/qav250-simulation-review_flight_gains_roll_p_only.txt`.
- First flight ULog: `data/first-flight-review/qav250-sim-2026-12-11-202638.ulg`; summary `data/first-flight-review/qav250-simulation-first-success.txt`.
- `data/first-flight-review/run_qav250_review.sh` runs only simulation, temporarily enables simulated GPS, disables simulated external-vision fusion and simulated geofence to isolate this test from preceding work, and restores simulator parameters. The first launch failed to arm with inherited GPS-disabled and incompatible geofence state. The first successful flight landed normally but its wrapper returned 127 after the script was modified during execution; the independently completed flight and saved log remain valid. The repeat returned exit 0.
- Simulator GPS was restored to 0, its value before this review; external-vision fusion and geofence action were restored to their prior values. No physical Pixhawk parameter or ESC setting was changed.

## Leads to

[[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]] · [[references/drone-qav250-esc-identification-and-calibration|ESC research]] · [[references/drone-gazebo-vehicle-models|estimated vehicle model]].
