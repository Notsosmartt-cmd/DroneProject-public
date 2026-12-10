---
title: >-
  D4: The classifier may be reading the exact shade of blue
category: projects
tags: [drone, problem, data]
node: problem
id: D4
area: data
status: open
lane: replay
relationships:
  - target: "[[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not]]"
    type: derived_from
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  The classifier may be reading the exact shade of blue (finding 80, not measured)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# D4: The classifier may be reading the exact shade of blue

**Status:** open (idea) · **Area:** data · **Tested first in:** replay · **Who:** software (an agent can close it)

## Problem and evidence

The classifier may be reading the exact shade of blue (finding 80, not measured)

## Fix

Candidate 14: retrain version 3.2 with more hue variation; no render

## Test and pass mark

The Gazebo figure test and the test split, five seeds

## History

- Entered 2026-12-09 from the roadmap's register (state then: idea).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not|finding 80]]
