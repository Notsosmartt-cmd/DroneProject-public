---
title: >-
  Finding 27: Gazebo's camera is an ideal 99.7-degree pinhole
category: projects
tags: [drone, finding, audit]
node: finding
id: 27
number: 27
status: recorded
when: 2026-12-08 (the audit's day)
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Gazebo's camera is an ideal 99.7-degree pinhole
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 27: Gazebo's camera is an ideal 99.7-degree pinhole

*Section of the audit: E. Simulation against the real flight.*

## What was found

**Gazebo's camera is an ideal 99.7-degree pinhole** (PX4 `mono_cam/model.sdf`: 1.74 rad, 1280 x 960, no noise, blur or exposure). The renders use 66 degrees. The band and the yaw gain are in image fractions, so a narrower real lens raises the loop gain; the review's estimate is about 1.8 times. The real field of view is to be measured (`docs/SIM_PLAN.md`, phase 10).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
