---
title: >-
  Finding 132: With the height correction working the Pi-speed ground-flow follow holds 4 of 5
category: projects
tags: [drone, finding, audit]
node: finding
id: 132
number: 132
status: recorded
sources:
  - "conversation"
created: 2026-12-11T19:59:12Z
updated: 2026-12-11T19:59:12Z
summary: >-
  With the height correction working the Pi-speed ground-flow follow holds 4 of 5
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 132: With the height correction working the Pi-speed ground-flow follow holds 4 of 5

*2026-12-11 14:35-15:00, round gfn10, problem F9; corrects [[projects/drone/findings/finding-131-the-pi-speed-ground-flow-follow|finding 131]].*

## What was found

**The high height of finding 131 was a fault of mine, not of the picture-height method.** The ground-flow thread (added in finding 129's round) filled the pose history from PX4 directly, without the simulated barometer error that the node's own sampling applies; the history then mixed two heights, and the picture-height correction (problem F4) could not settle: in rounds gfn4 and gfn9 its bias estimate stayed at -0.3 to +0.1 m while the simulated drift reached 0.8 m, even at the PC's speed. The thread now applies the same error (`alt_err_shared` in `node/src/main.cpp`).

After the fix (round gfn10, the Pi's speed, GPS fusion off, barometer drift on, 5 runs one per PX4 start):

| | lasted the 100 s | beyond 3.2 m | under 1.8 m |
|---|---|---|---|
| **after the fix** | **4 of 5** (one lost the wearer at 30 s) | **22-31%** | 5-8% |
| before (gfn5) | 3 of 5 | 39-58% | 5-6% |
| GPS on, Pi speed (R026) | 8 of 8 | 13-16% | 7-8% |

The picture correction now follows the drift: its bias estimate ended at +0.80 to +0.87 m against the 0.8 m drift, so the corrected height ended within 0.07 m of PX4's own. It got about 4.5 picture heights a second at the Pi's speed (10-11 at the PC's), enough. A gap to GPS remains (22-31% against 13-16% beyond 3.2 m).

## Record

- `tools/audit/results/2026-12-10/chain_gfn10/`; WSL `~/node_logs/chain_20261210_gfn10/`; the picture-height check printed in the session from each run's `alt_bias_est_m` and `alt_seen_m`.

## Leads to

The remaining gap at the Pi's speed (candidates: declaring the estimate's age to PX4, `EKF2_EV_DELAY`; the follow law's use of PX4's integrated position between the Pi's sightings); rounds gfn3-gfn4 (PC speed, finding 128) flew with the broken correction and may do better again. [[projects/drone/problems/F9-the-follow-fails-under-gps-error|F9]], [[projects/drone/problems/F4-at-2-m-up-the-height-rests|F4]].
