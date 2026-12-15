---
title: >-
  S17: Reproduce Gazebo results and build offline simulation scoring fixtures
category: projects
tags: [drone, problem, simulator]
node: problem
id: S17
area: simulator
status: done
track: software
sources:
  - "conversation"
created: 2026-12-13T03:07:45Z
updated: 2026-12-13T03:17:37Z
summary: >-
  Reproduce Gazebo results and build offline simulation scoring fixtures
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# S17: Reproduce Gazebo results and build offline simulation scoring fixtures

## Problem and evidence

[[projects/drone/findings/finding-168-all-ten-cross5-runs-finished-but|168]] found different answers for completion, visibility and physical separation. Future simulator changes need a repeatable baseline with each measure named.

## Fix

Follow [[projects/drone/plan/gazebo-simulation-execution|the Gazebo plan]] G0 and offline portions of G1. Adapt the existing course_score.py, gap_score.py and follow_place_score.py in tools/audit. Preserve original logs and legacy values. Record remaining runner, environment and backend decisions for G1–G3.

## Test and pass mark

Reproduce ten completed cross5 runs and two positive visibility windows. Match the signed minimum of −0.37 m, horizontal minimum of 0.02 m and overhead proxy of 1.32 m to saved precision. Verify repeat reads, missing truth, early termination and a never-started case. Link the event table and comparison report before closing.

## History

- 2026-12-12 — [[projects/drone/rounds/R032-reproduce-gazebo-outcomes-and-audit-truth-joins|R032]] reproduced the reference and passed the three saved-run fixtures. [[projects/drone/problems/S18-give-gazebo-runs-versioned-scenarios-and-isolated|S18]] carries the scenario and runner work.
- 2026-12-12 — Opened as an independent software handoff in [[projects/drone/plan/work-order-software|Ready]].
