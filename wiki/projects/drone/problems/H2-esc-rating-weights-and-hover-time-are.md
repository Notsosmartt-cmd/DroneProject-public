---
title: >-
  H2: ESC rating, weights and hover time are not known
category: projects
tags: [drone, problem, bench]
node: problem
id: H2
area: bench
status: open
lane: bench or field
track: hardware
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  The ESC rating is unknown; the pack and the drone are not weighed; the first hover is not timed
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# H2: ESC rating, weights and hover time are not known

**Status:** open (open) · **Area:** bench · **Tested first in:** bench or field · **Who:** hardware (needs the owner's hands)

## Problem and evidence

The ESC rating is unknown; the pack and the drone are not weighed; the first hover is not timed

## Fix

Read ESC labels when practical; record hover current when a controlled hover is achieved. The owner has no scale, so weighing is not a prerequisite for diagnosing the first flight.

## Test and pass mark

Record available weight, hover throttle and hover current when measurable (feeds S7 and F7).

## History

- Entered 2026-12-09 from the roadmap's register (state then: open).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
