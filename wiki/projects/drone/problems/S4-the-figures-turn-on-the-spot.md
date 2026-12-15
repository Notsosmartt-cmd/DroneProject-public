---
title: >-
  S4: The figures turn on the spot
category: projects
tags: [drone, problem, simulator]
node: problem
id: S4
area: simulator
status: done
lane: Gazebo
relationships:
  - target: "[[projects/drone/findings/finding-079-in-closed-loop-with-the-people]]"
    type: derived_from
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T13:09:12Z
summary: >-
  The figures turn 180 degrees on the spot, and the first frames after the turn read "not target" at 0.7-0.99 (finding 79)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# S4: The figures turn on the spot

**Status:** done · **Area:** simulator · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

The figures turn 180 degrees on the spot, and the first frames after the turn read "not target" at 0.7-0.99 (finding 79)

## Fix

Turning arcs in the figure paths (`sim/gazebo/mpfb_figures.py`); a stop, a turn-back and a path across for F2 and F3; more motion clips if the walk and idle are not enough

## Test and pass mark

The paths' turn rate under 90 degrees a second everywhere; the true positions still match the picture

## History

- Entered 2026-12-09 from the roadmap's register (state then: not built).
- 2026-12-10: round R019 ([[projects/drone/findings/finding-102-figures-that-turn-at-most-90|finding 102]]): turns at most 90 deg/s built and flown; no difference for the lock. Done; the crossing-path course is F3's.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]]
