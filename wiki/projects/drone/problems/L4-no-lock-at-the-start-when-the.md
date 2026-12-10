---
title: >-
  L4: No lock at the start when the person's back is turned
category: projects
tags: [drone, problem, lock]
node: problem
id: L4
area: lock
status: open
lane: Gazebo
relationships:
  - target: "[[projects/drone/findings/finding-079-in-closed-loop-with-the-people]]"
    type: derived_from
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:11Z
summary: >-
  No lock at the start when the person has their back to the drone (follow sets, finding 79)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# L4: No lock at the start when the person's back is turned

**Status:** open (not built (the course starts back-on)) · **Area:** lock · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

No lock at the start when the person has their back to the drone (follow sets, finding 79)

## Fix

Procedure first: Offboard is switched on with the wearer facing the drone. Later L6

## Test and pass mark

The follow course started with the target facing the drone: locked within 3 s in every run

## History

- Entered 2026-12-09 from the roadmap's register (state then: not built (the course starts back-on)).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]]
