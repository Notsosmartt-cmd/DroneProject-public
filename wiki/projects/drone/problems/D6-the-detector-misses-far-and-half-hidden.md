---
title: >-
  D6: The detector misses far and half-hidden people
category: projects
tags: [drone, problem, data]
node: problem
id: D6
area: data
status: waiting
lane: a data version, bench or field
track: software
blocked_by: "H5"
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  The tuned detector finds 31-38% of people beyond 15 m; the 8-bit detector gave no box on a half-hidden person
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# D6: The detector misses far and half-hidden people

**Status:** waiting (waits on the camera) · **Area:** data · **Tested first in:** a data version, bench or field · **Who:** software (an agent can close it); waits for H5

## Problem and evidence

The tuned detector finds 31-38% of people beyond 15 m; the 8-bit detector gave no box on a half-hidden person

## Fix

Measure the camera's own detector (S6) before more training; far and half-hidden people in D1's detector set

## Test and pass mark

Found in 90% of visible frames at each rung's distance and at 15-20 m

## History

- Entered 2026-12-09 from the roadmap's register (state then: waits on the camera).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
