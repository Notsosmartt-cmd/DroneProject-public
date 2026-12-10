---
title: >-
  L3: The node stops 3 s after a drop while the tracker still has the person
category: projects
tags: [drone, problem, lock]
node: problem
id: L3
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
updated: 2026-12-10T06:06:33Z
summary: >-
  The node stops 3 s after a drop although the tracker still has the same person on the same track (finding 79: 7 of 38 gaps over 3 s, each ended by the person turning)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# L3: The node stops 3 s after a drop while the tracker still has the person

**Status:** open (not built) · **Area:** lock · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

The node stops 3 s after a drop although the tracker still has the same person on the same track (finding 79: 7 of 38 gaps over 3 s, each ended by the person turning)

## Fix

A held state: keep turning with the dropped track, without moving forward, for up to 10 s; lock again on "target" answers; stop as now when the track itself is lost

## Test and pass mark

Gazebo: no run ends on a back view shorter than 10 s; no wrong follow over 1 s

## History

- Entered 2026-12-09 from the roadmap's register (state then: not built).
- 2026-12-10: rounds R008 and R009: every short run ended on this 3 s limit, after a drop or a broken track with the target's back turned (lock back after 1.8 s and 4.9 s in the two cases where the target turned).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]]
