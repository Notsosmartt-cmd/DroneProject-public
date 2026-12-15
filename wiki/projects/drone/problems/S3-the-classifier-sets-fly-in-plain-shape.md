---
title: >-
  S3: The classifier sets fly in plain-shape worlds
category: projects
tags: [drone, problem, simulator]
node: problem
id: S3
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
updated: 2026-12-10T11:27:11Z
summary: >-
  The classifier sets flew in the plain-shape worlds; Pine Ridge's dark trunks already changed the back-view answer (finding 79)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# S3: The classifier sets fly in plain-shape worlds

**Status:** done · **Area:** simulator · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

The classifier sets flew in the plain-shape worlds; Pine Ridge's dark trunks already changed the back-view answer (finding 79)

## Fix

The textured look (`make_world.py --look textured`) for every set that judges the classifier; ground and bark from the Poly Haven textures already on disk

## Test and pass mark

Part of the figure test: the same figure scored against plain and textured backgrounds

## History

- Entered 2026-12-09 from the roadmap's register (state then: the look exists; not used in the chain).
- 2026-12-10: round R015 ([[projects/drone/findings/finding-098-in-the-textured-grass-and-trees|finding 98]]): the textured copy reads the same as the plain one; done.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]]
