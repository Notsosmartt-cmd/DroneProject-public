---
title: >-
  P3: Two sessions used the simulator at once
category: projects
tags: [drone, problem, records]
node: problem
id: P3
area: records
status: done
lane: a written rule
relationships:
  - target: "[[projects/drone/findings/finding-076-the-render-work-and-the-simulator]]"
    type: derived_from
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  Two sessions used the simulator, the graphics card and the memory at once (finding 76)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# P3: Two sessions used the simulator at once

**Status:** done (rule in force) · **Area:** records · **Tested first in:** a written rule · **Who:** software (an agent can close it)

## Problem and evidence

Two sessions used the simulator, the graphics card and the memory at once (finding 76)

## Fix

One session owns the loop; the chain driver already refuses to start while a PX4 runs

## Test and pass mark

No set skipped or crashed for that reason in a round

## History

- Entered 2026-12-09 from the roadmap's register (state then: rule in force).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-076-the-render-work-and-the-simulator|finding 76]]
