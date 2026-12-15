---
title: >-
  Finding 111: The follow's band does not depend on the frame rate
category: projects
tags: [drone, finding, audit]
node: finding
id: 111
number: 111
status: recorded
sources:
  - "conversation"
created: 2026-12-11T01:24:38Z
updated: 2026-12-11T01:24:38Z
summary: >-
  The follow's band does not depend on the frame rate
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 111: The follow's band does not depend on the frame rate

*Read 2026-12-10 20:00 from rounds R020b, R021b, R023 and R024 together.*

## What was found

The 2.5 m follow flown at the PC's speed (Gazebo's camera at 30 frames a second, the node taking frames as fast as the 640 px detector allows) and at the Pi's (one frame every 0.13 s plus 0.2 s of delay) gives the same result in every round: 77-82% of the time in the band (1.8-3.2 m) and the same overshoot to 4.5-5.1 m after each corner. Measuring the person more often would not move the band.

How the follow works now: the person's place on the ground comes from each processed frame (range from the box's feet or head row with the camera's height and tilt, bearing from the box's centre, both placed with the drone's position); their velocity is a straight-line fit over the last 0.5 s (short) and 1.5 s (long); the drone's own velocity comes from PX4's estimator (GPS and IMU), read at 30-50 Hz; the node sends PX4 a velocity 20 times a second, and PX4 holds it at a few hundred Hz. What sets the overshoot: the fit needs about half a second to see the person set off, forward acceleration is capped at 2 m/s2, and at a corner the camera turns toward the person first. Two changes to the follow law (R023: no backing from a departing person; R024: the person's speed kept while it rises) gave no gain beyond the run-to-run spread.

The ground-flow velocity proposal measures the drone's own speed from the ground, not the person's: it answers flight under GPS error ([[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]]), not the band.

## Record

- `tools/audit/results/2026-12-10/chain_r020b/`, `chain_r021b/`, `chain_r023b/`, `chain_r024/`; rounds R020-R024.
- Settings: `node/config/sim.conf` (`loop_hz = 20`, `follow_window_s = 1.5`, `follow_fast_window_s = 0.5`, `max_forward_accel_m_s2 = 2`); Gazebo camera `update_rate` 30.

## Leads to

[[projects/drone/problems/F1-the-follows-limits-were-set-for-9|F1]]: the levers are the fit's reaction time, the acceleration cap against the gap protection, and the corner turn, not the frame rate.
