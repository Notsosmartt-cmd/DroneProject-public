---
title: >-
  Finding 168: All ten cross5 runs finished but only two met the visibility check around 15 seconds
category: projects
tags: [drone, finding, audit]
node: finding
id: 168
number: 168
status: recorded
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T03:03:36Z
updated: 2026-12-13T03:03:36Z
summary: >-
  All ten cross5 runs finished but only two met the visibility check around 15 seconds
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 168: All ten cross5 runs finished but only two met the visibility check around 15 seconds

## What was found

December 12, existing Gazebo records only. WSL Ubuntu 24.04 reported Gazebo Sim 8.15.0. The profile check passed with three legacy still-grid gaps (r3, r25, r2). The v3.5 near band exists separately. All readiness unit cases passed. No simulator server, flight or physical test was started.

| Saved set | Completed | Mean in band GPS on / off |
|---|---:|---:|
| chip14 | 8/8 | 77.72% / 73.65% |
| rolled | 6/6 | 77.47% / 74.20% |
| course_cross | 1/6 | 60.00% / 61.97% |
| cross5 | 10/10 | 39.80% / 38.32% |

Unweighted means of saved in_band_pct by gps, including ended runs with reported values. Different courses, durations and software revisions prevent a causal comparison. The band uses forward distance and has limited meaning during a pass overhead.

## Record

Reproduce from the repo root with `python -I tools/flight_profile.py --check`, `python -I tools/one_button/ready.py`, `python -I tools/audit/course_score.py cross5` and `python -I tools/audit/gap_score.py cross5`. Source rows are in `tools/audit/results/follow_places/<set>.csv` and logs in `sim/flights/places/<set>/`.

All ten cross5 runs lasted 60 s. Only GPS run 2 and no-GPS run 5 had locked_seen on over half the samples in seconds 12–18. This proxy cannot establish identity or continuous loss. Full-window central 60% coverage ranged 88.7–95.6%, distinct from F3's restricted window. The minimum projected distance was −0.37 m. Minimum horizontal separation was 0.02 m. The minimum body reference height above the assumed 1.72 m head when within 0.7 m horizontally was 1.32 m. These are different metrics. The latter ignores vehicle volume, terrain and pose.

## Leads to

[[projects/drone/plan/gazebo-simulation-execution|Gazebo handoff]] and [[projects/drone/findings/finding-165-a-wearer-who-walks-back-at|165]]. Score visibility, geometry and completion separately.
