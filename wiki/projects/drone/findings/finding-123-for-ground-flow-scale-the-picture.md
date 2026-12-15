---
title: >-
  Finding 123: For ground-flow scale the picture-corrected height beats the raw barometer
category: projects
tags: [drone, finding, audit]
node: finding
id: 123
number: 123
status: recorded
sources:
  - "conversation"
created: 2026-12-11T15:31:46Z
updated: 2026-12-11T15:31:46Z
summary: >-
  For ground-flow scale the picture-corrected height beats the raw barometer
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 123: For ground-flow scale the picture-corrected height beats the raw barometer

*2026-12-11 11:40, software test 4 of [[projects/drone/plan/ground-flow-velocity-proposal|the ground-flow proposal]] (problem F9). The ground-flow speed scales one for one with the camera's height above the ground (finding 119), so each height source's error is the speed's error. On the grass follow recording of test 2 (100 s in Offboard, 2,000 control steps), each source the node logs against the camera's true height (2.23-2.46 m).*

## What was found

| height source (node log column) | constant offset from the camera | spread after the offset (sd / p90) |
|---|---|---|
| PX4's altitude (`alt_m`, barometer and GPS fused; no drift in this run) | -0.24 m (the camera sits 0.24 m above the body's origin) | 0.8% / 1.4% |
| the node's corrected height (`alt_seen_m`, the barometer with the picture's bias estimate) | -0.36 m | 1.2% / 2.0% |
| height from the picture alone (`cam_height_pic_m`, from the wearer's box) | -0.11 m | 1.4% / 2.2% |

1. **Every source has a constant offset to calibrate once** (the camera's mounting height above the body, the figure's height in the picture model); after it, each spreads by 1-2%, so 1-2% of the speed.
2. **The barometer's drift is the danger on the real drone,** not its spread: the simulator's drift model the GPS rounds use (`sim_alt_drift_m_s` 0.01 m/s up to `sim_alt_err_max_m` 0.8 m) reaches 0.8 m in 80 s, a third of 2.35 m, and so a third of the speed, uncorrected. The picture-corrected height (problem F4) bounds it; the raw barometer must not set the scale.
3. Not measured here: the picture height while no person is in view (the patrol and search checkpoints), and rotor wash near the ground.

## Record

- The comparison printed in the session from `run_20261211_093119.csv` and `gf_follow_flight.json` (WSL `~/node_logs/chain_20261210_gf3`).

## Leads to

Ground-flow takes its scale from the node's picture-corrected height (`alt_seen_m`) with a calibrated camera offset; test 6 (closed loop with GPS off) flies it with the barometer drift on. [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]], [[projects/drone/problems/F4-at-2-m-up-the-height-rests|F4]].
