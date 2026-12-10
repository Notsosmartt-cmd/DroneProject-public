---
title: >-
  Finding 87: How fast the follow moves, reacts and detects: 1 m/s behind a walker with 2.5 m/s in hand, 0.05 s from frame to command on the PC and 0.22 s at the Pi's speed, at rest about 0.9 s after a stop is seen
category: projects
tags: [drone, finding, audit]
node: finding
id: 87
number: 87
status: recorded
when: 2026-12-10 00:50-01:00
sources:
  - "local: tools/audit/results/2026-12-10/speed_report.txt"
  - "local: tools/audit/results/2026-12-10/lock_time_r008.txt"
created: 2026-12-10T05:58:57Z
updated: 2026-12-10T05:58:57Z
summary: >-
  In simulation at 2.5 m behind: the drone follows a walker at 1.0 m/s and reaches 2.5 m/s catching up; frame to command 44-60 ms on the PC and 219 ms at the Pi's speed; after a stop shows, the forward command is at zero in 0.4-0.55 s and the drone at rest in 0.75-0.95 s, 1.0-1.3 m from the person; th
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 87: How fast the follow moves, reacts and detects: 1 m/s behind a walker with 2.5 m/s in hand, 0.05 s from frame to command on the PC and 0.22 s at the Pi's speed, at rest about 0.9 s after a stop is seen

*Read from the logs of [[projects/drone/rounds/R006-braking-room-and-a-later-fade-second|round R006]], [[projects/drone/rounds/R007-height-from-the-picture-against-a-drifting|round R007]] and [[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|round R008]], 2026-12-10 00:50-01:00. Simulation only; nothing here is measured on the drone.*

## What was found

**Moving** (follow at 2.5 m behind, 2 m up; the person walks at about 1.0-1.2 m/s):

| | Value | Where it comes from |
|---|---|---|
| Limits set | 2.5 m/s forward, 1.5 m/s backward, 2.0 m/s² forward, 60°/s turn | `sim/flight_profile.json`, near limits |
| Drone's speed while following | 1.0 m/s median; 1.9-2.5 m/s at the 95th percentile; 2.5-2.6 m/s highest | catching up after a stop or from the start |
| Turn rate used | 3-18°/s at the 95th percentile, 31°/s highest | straight walks with turns at the ends; the limit was never reached |

**Reacting:**

| | PC speed (30 frames a second) | The Pi's speed (5.6 frames a second, 0.2 s extra delay) |
|---|---|---|
| Frame taken to command sent | 44-60 ms median, 67-76 ms 95% | 219 ms median, 237 ms 95% |
| Person stops: forward command at zero | 0.40-0.55 s after the stop shows | 0.45-0.55 s |
| Person stops: drone at rest | 0.75-0.90 s after the stop shows (one of 5: 2.3 s) | 0.80-0.95 s |
| Nearest during the stop | 1.07-1.27 m | 1.02-1.13 m |

"After the stop shows" is from when the person's speed, averaged over 0.75 s, falls under 0.45 m/s; the person began slowing up to 0.4 s before that. So from the start of a stop to the drone at rest is about 1.2-1.3 s, and the gap closes from 2.6-2.7 m to 1.0-1.3 m. The Pi's slower frames cost little here: the braking limit, not the frame rate, sets the stop.

**Detecting:**

| | Value | Where measured |
|---|---|---|
| Detector, one frame | 28-30 ms on the PC; 107 ms median (121 ms 95%) on the Pi at 320 px, 9.2 frames a second | the Pi 4 benchmark, 2026-12-04 |
| Classifier, one person | 14.4 ms on the Pi at 128 px (24.3 ms at 192 px) | finding 46 |
| Target found while in view | 96-100% of the time; beyond 15 m 82-95%; side views 81-97% | the follow sets of rounds R003 to R006 |
| First lock, target front or side on | 0.03-0.04 s after the first detection (1 to 2 frames) | round R008, 2 runs |
| First lock, target's back turned | not until they turn: 1.0 s and 2.9 s in the two cases | round R008 |
| Lock back after a drop | 1.8 s and 4.9 s when the target turned; never inside the 3 s limit otherwise | round R008, 6 drops |

## Record

- Tools: `tools/audit/speed_report.py` (speed, timing, stops) and `tools/audit/lock_time.py` (time to lock), run in WSL on the node's logs.
- Saved output: `tools/audit/results/2026-12-10/speed_report.txt`, `lock_time_r008.txt`.
- Limits: 3 follow runs of 42-100 s at PC speed and 1 of 100 s at the Pi's speed, 11 stops in all (2 at the end of a run, where the log ends before the drone is at rest); the person's place is worked out from the drone's place and the true distance along its nose, so their speed is noisy while the drone turns; the Pi's times are the detector and the classifier alone on recorded video, not the whole node with the camera; a real quad stops less cleanly than the simulated one.

## Leads to

[[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]] (the 1 m closest on a dead stop is the braking distance, not the frame rate), [[projects/drone/problems/F3-the-drone-turns-too-slowly-for-a|F3]] (turning was never near its limit in these walks; the hard case is a person turning close by), [[projects/drone/problems/L2-after-a-drop-the-evidence-keeps-sinking|L2]], [[projects/drone/problems/L3-the-node-stops-3-s-after-a|L3]] (the lock has no way back from behind).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
