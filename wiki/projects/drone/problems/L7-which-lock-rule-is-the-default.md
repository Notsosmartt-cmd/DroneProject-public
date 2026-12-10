---
title: >-
  L7: Which lock rule is the default
category: projects
tags: [drone, problem, lock]
node: problem
id: L7
area: lock
status: open
lane: Gazebo
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T06:06:33Z
summary: >-
  Which lock rule is the default, per frame or per second
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# L7: Which lock rule is the default

**Status:** open (open) · **Area:** lock · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

Which lock rule is the default, per frame or per second

**2026-12-10 ([[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]], [[projects/drone/rounds/R009-the-matched-crop-under-the-per-second|R009]], [[projects/drone/findings/finding-088-with-the-matched-crop-the-per|finding 88]]):** the same set with the matched crop: per-second rule 2 of 5 runs passed, lock on the target 98%, no crossing dropped it, one wrong follow of 4.0 s after a tracker swap; per-frame rule 0 of 5, lock on the target 93%, 6 of 18 crossings dropped it, no wrong follow.

## Fix

Decided on the same sets once L1 to L3 are in

## Test and pass mark

The rule that passes the hover sets and the follow rungs with no wrong follow

## History

- Entered 2026-12-09 from the roadmap's register (state then: open).
- 2026-12-10: not decided. The per-second rule is the candidate; it cannot be the default until a tracker swap no longer gives a wrong follow over 1 s (L9, L10).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
