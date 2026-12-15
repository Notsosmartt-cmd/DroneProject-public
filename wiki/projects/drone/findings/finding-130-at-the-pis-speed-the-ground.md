---
title: >-
  Finding 130: At the Pi's speed the ground-flow follow trails the wearer three times as much
category: projects
tags: [drone, finding, audit]
node: finding
id: 130
number: 130
status: recorded
sources:
  - "conversation"
created: 2026-12-11T19:00:39Z
updated: 2026-12-11T19:00:39Z
summary: >-
  At the Pi's speed the ground-flow follow trails the wearer three times as much
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 130: At the Pi's speed the ground-flow follow trails the wearer three times as much

*2026-12-11 13:37-14:00, round gfn5, problem F9. The estimator now runs in a thread of its own on every frame the camera delivers (`gf_own_thread`, default on; `run_ground_flow` in `node/src/vision/pipeline.cpp`), tracked at half resolution (`gf_scale` 0.5), independent of the detector's pace (finding 126).*

## What was found

**Accuracy, GPS fused, not sending** (one follow run): 30 estimates a second; error 0.078 m/s mean (p90 0.114) at true speeds over 0.6 m/s, 0.006 near hover. Slightly worse than full resolution in the vision thread (0.063, finding 125), and inside the proposal's marks.

**Closed loop at the Pi's speed** (vision one frame per 0.13 s with 0.2 s extra delay, as the Pi-speed sets; ground-flow still on every camera frame; GPS fusion off 10 s after arming; five runs, one per PX4 start):

| | lasted the 100 s | over 3.2 m | under 1.8 m |
|---|---|---|---|
| ground-flow, Pi speed (gfn5) | 3 of 5 (two lost the wearer at 30 s) | **39-58%** | 5-6% |
| GPS on, Pi speed (R026, 8 runs) | 8 of 8 lasting with the far-walker fix | 13-16% | 7-8% |
| ground-flow, PC speed (finding 125) | 6 of 7 | 12-22% | 5-13% |

PX4 used the vision velocity in every run. The Pi's slower and later sightings of the wearer, which GPS-based flight absorbs, make the ground-flow follow fall far behind; the cause is not found yet. The simulated Pi delay is applied to the vision results only, not to the frames the estimator reads, so it is not the estimator's own lag. Candidates: PX4's position integrated from velocity drifting between the late sightings (the follow places the person with PX4's position), and the vision delay not declared to PX4 (`EKF2_EV_DELAY`, 0 by default).

## Record

- `tools/audit/results/2026-12-10/chain_gfn5/`; WSL `~/node_logs/chain_20261210_gfn5/` (`_gf.csv` per run: 30 estimates a second); the check run against `gfn_check_half_flight.json`.

## Leads to

Find why the follow trails at the Pi's speed with ground-flow (PX4's position drift against the true one; `EKF2_EV_DELAY`; the follow law's use of PX4's position); problem F9 stays in progress.
