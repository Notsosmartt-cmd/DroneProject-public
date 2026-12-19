---
title: >-
  H4: Failsafe and range checks are owed
category: projects
tags: [drone, problem, bench]
node: problem
id: H4
area: bench
status: open
lane: bench or field
track: hardware
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  Radio-loss, range and in-flight failsafe checks are not done; the props-off checks are owed again on PX4 1.18
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# H4: Failsafe and range checks are owed

**Status:** open (open) · **Area:** bench · **Tested first in:** bench or field · **Who:** hardware (needs the owner's hands)

## Problem and evidence

Radio-loss, range and in-flight failsafe checks are not done; the props-off checks are owed again on PX4 1.18

## Fix

The Stage 2 list

## Test and pass mark

Stage 2's exit

## History

- Entered 2026-12-09 from the roadmap's register (state then: open).
- 2026-12-19: radio off on the bench, propellers off, on the present settings: noticed in 0.5 s, back when the radio is on ([[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]]). The landing that should follow (about 5 s later) and the range are still not checked.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
