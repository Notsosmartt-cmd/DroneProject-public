---
title: >-
  Finding 131: The Pi-speed ground-flow follow trails mostly because its height reads high
category: projects
tags: [drone, finding, audit]
node: finding
id: 131
number: 131
status: recorded
sources:
  - "conversation"
created: 2026-12-11T19:35:39Z
updated: 2026-12-11T19:35:39Z
summary: >-
  The Pi-speed ground-flow follow trails mostly because its height reads high
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 131: The Pi-speed ground-flow follow trails mostly because its height reads high

> **Corrected by [[projects/drone/findings/finding-132-with-the-height-correction-working-the|finding 132]]:** the height read high because of a fault in the ground-flow thread (it filled the pose history without the simulated barometer error), not because the picture correction is too slow at the Pi's speed.

*2026-12-11 14:00-14:35, rounds gfn6-gfn9, problem F9; follows [[projects/drone/findings/finding-130-at-the-pis-speed-the-ground|finding 130]] (at the Pi's speed the GPS-off follow trailed beyond 3.2 m 39-58% of the time against 13-16% with GPS).*

## What was found

1. **Not the people's boxes:** widening the margin kept around people from 20 to 150 px (they are 0.2 s old at the Pi's speed) changed nothing (2 of 3 lasting, 34-48% beyond 3.2 m; `gf_box_margin_px`).
2. **The estimator's speed read 17-21% high, and PX4's position drifted with it.** One Pi-speed run logged against the true pose (gfn7-gfn8): PX4 believed it flew 121.8 m where it flew 97.8 m (1.245), drifting 6.5 m from the truth in 100 s; the estimates' speed was 1.17 times the true speed (median, 2,403 moving estimates), and the height the estimator used was 1.18 times the camera's true height. A velocity read too high makes PX4 hold back, so the drone trails.
3. **The height is the node's corrected height** (`alt_used`: PX4's height plus the simulated barometer drift, `sim_alt_drift_m_s` 0.01 m/s to 0.8 m, less the picture's bias estimate), which runs high at the Pi's speed, where the picture correction gets fewer and later sightings. PX4's own relative altitude plus the mounting height was within 0.4% of the truth in the same run (the simulated drift is the node's, not PX4's).
4. **With the drift off** (gfn9, 3 runs): 2 of 3 lasted, beyond 3.2 m 26-37%: better than 39-58%, not yet the 13-16% with GPS. So the height explains most of the gap, not all; the rest is not found.

## Record

- `tools/audit/results/2026-12-10/chain_gfn6/` to `chain_gfn9/`; the comparisons printed in the session from WSL `~/node_logs/chain_20261210_gfn8/` (`_gf.csv` now logs `height_m` and PX4's `px4_rel_alt_m` per estimate) and `gfn_pi_truth_flight.json`.

## Leads to

A better height for ground-flow (problem F4: the barometer short-term, the picture long-term, its convergence at the Pi's speed measured; or the estimator's own consistency with the vertical speed), then the Pi-speed closed loop again; the remaining gap after that. [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]], [[projects/drone/problems/F4-at-2-m-up-the-height-rests|F4]].
