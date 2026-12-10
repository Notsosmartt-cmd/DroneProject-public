---
title: >-
  H3: No serial lead from the Pi to the Pixhawk
category: projects
tags: [drone, problem, bench]
node: problem
id: H3
area: bench
status: open
lane: bench or field
track: hardware
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  The Pi reaches the Pixhawk through the PC; the serial lead to TELEM2 is not bought
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# H3: No serial lead from the Pi to the Pixhawk

**Status:** open (open) · **Area:** bench · **Tested first in:** bench or field · **Who:** hardware (needs the owner's hands)

## Problem and evidence

The Pi reaches the Pixhawk through the PC; the serial lead to TELEM2 is not bought

## Fix

The lead from the build checklist; the kill test again over it

## Test and pass mark

Phase 9's kill test on the lead: PX4 in Hold within 1.5 s

## History

- Entered 2026-12-09 from the roadmap's register (state then: open).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
