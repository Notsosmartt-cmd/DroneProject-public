---
title: >-
  Finding 133: Declaring the estimate's age to PX4 lets every Pi-speed ground-flow follow last
category: projects
tags: [drone, finding, audit]
node: finding
id: 133
number: 133
status: recorded
sources:
  - "conversation"
created: 2026-12-11T20:23:15Z
updated: 2026-12-11T20:23:15Z
summary: >-
  Declaring the estimate's age to PX4 lets every Pi-speed ground-flow follow last
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 133: Declaring the estimate's age to PX4 lets every Pi-speed ground-flow follow last

*2026-12-11 15:00-15:23, round gfn11, problem F9; follows [[projects/drone/findings/finding-132-with-the-height-correction-working-the|finding 132]]. Each ground-flow velocity describes the last 0.1 s of motion and reaches PX4 about 50-60 ms after its middle; PX4 assumes 0 unless told (`EKF2_EV_DELAY`, ms). Here set to 60, everything else as finding 132 (the Pi's speed, GPS fusion off, barometer drift on, one run per PX4 start).*

## What was found

| | lasted the 100 s | beyond 3.2 m | under 1.8 m | wrong follow |
|---|---|---|---|---|
| **`EKF2_EV_DELAY` 60 ms** | **5 of 5** | 19-31% | 6-7% | none |
| 0 ms (finding 132) | 4 of 5 | 22-31% | 5-8% | none |
| GPS on, Pi speed (R026) | 8 of 8 | 13-16% | 7-8% | none |

Declaring the delay costs nothing and every run lasted; the time trailing beyond the band is about the same. The follow with GPS off and only the node's ground-flow velocity at the Pi's speed is now in band about 65-75% of the time against about 80% with GPS.

## Record

- `tools/audit/results/2026-12-10/chain_gfn11/`; set `gfn_pid_[a-e]` in `tools/chain_gazebo_leg.sh`.

## Leads to

`EKF2_EV_DELAY` 60 goes with the ground-flow setup (PX4's parameters for flight without GPS: `EKF2_EV_CTRL` 4, `EKF2_EV_DELAY` 60, then `EKF2_GPS_CTRL` 0 or the fence-only design). The remaining trailing (about twice GPS's) and test 8 (the obstacle cue) are next. [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]].
