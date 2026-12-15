---
title: >-
  R032: Reproduce Gazebo outcomes and audit truth joins offline
category: projects
tags: [drone, round, simulator]
node: round
id: R032
seq: 32
kind: simulator
status: done
call: adopted
prev: "[[projects/drone/rounds/R031-audit-real-and-rendered-coverage-and-specify]]"
next: "[[projects/drone/rounds/R033-add-versioned-scenarios-and-isolated-gazebo-attempts]]"
sources:
  - "conversation"
created: 2026-12-13T03:16:35Z
updated: 2026-12-13T03:18:22Z
summary: >-
  Reproduce Gazebo outcomes and audit truth joins offline
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# R032: Reproduce Gazebo outcomes and audit truth joins offline

## What changes and why

Add an offline attempt reader under tools/audit. Preserve the published course measures and report horizontal separation and overhead proxy separately. Expose each control state change with its capture timestamp when the frame joins.

## How it is judged

Reproduce [[projects/drone/findings/finding-168-all-ten-cross5-runs-finished-but|168]]. Byte-compare two cross5 reports. Exercise an incomplete course, attempts that never followed, and a run with missing truth.

## What ran

`python -I tools/audit/test_sim_run_report.py` passed three fixture tests. `sim_run_report.py` ran over cross5, course_cross and pi_tuned. Readiness unit checks passed, Gazebo confirmed 8.15.0, and profile check reproduced the three still-grid gaps.

## Results

The report retained 28 attempts. Cross5 reproduced 10 completions and 2 positive legacy visibility windows. Reported minima at saved precision were −0.37 m signed forward, 0.02 m horizontal and 1.32 m body over assumed head height. Course_cross completed once and ended through target loss five times. Pi_tuned completed once, lost tracking seven times and never started following four times. Those four have null geometry and an explicit no-interval issue. The fixture with removed truth also returns null geometry.

## Call

Adopt the saved-run reader and baseline fixtures. The active interval still uses the legacy one-second tail, and the overhead value remains a reference-point proxy. Continue with versioned scenario metadata and a runner that owns its processes before changing worlds.

## Problems touched

[[projects/drone/problems/S17-reproduce-gazebo-results-and-build-offline-simulation|S17]].

## Outputs

`sources/downloads/gazebo_r032/sim_attempts.json`. Each attempt has nested state events, join counts and issues. The reusable tools are `tools/audit/sim_run_report.py` and `tools/audit/test_sim_run_report.py`.
