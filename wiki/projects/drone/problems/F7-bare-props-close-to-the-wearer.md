---
title: >-
  F7: Bare props close to the wearer
category: projects
tags: [drone, problem, follow]
node: problem
id: F7
area: follow
status: open
lane: bench or field, a written rule
track: hardware
blocked_by: "H2"
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T04:41:12Z
summary: >-
  At the follow distance the owner wants (about 2 to 2.5 m behind at 2 m up, see the follow goal) the bare props are about 2 m from the wearer, and the drone has not been weighed.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# F7: Bare props close to the wearer

**Status:** open (guards to choose; drone to weigh) · **Area:** follow · **Tested first in:** bench or field, a written rule · **Who:** hardware (needs the owner's hands); waits for H2

## Problem and evidence

At the follow distance the owner wants (about 2 to 2.5 m behind at 2 m up, see the follow goal) the bare props are about 2 m from the wearer, and the drone has not been weighed.

## Fix

Prop guards (the owner's decision, 2026-12-09; on `docs/BUILD_CHECKLIST.md`, no part chosen or priced yet). Weigh the drone with them fitted (H2). The close follow passes in simulation at the Pi's speed with the gap protected (F2) before it is flown.

## Test and pass mark

A line in the build tracker with the guards fitted and the weight; F2 done.

## What others do

From [[references/drone-close-follow-height-and-distance-research|the close-follow research page]]: the camera-follow drones found that follow 2-5 m away at head height or below are palm-sized with full prop guards; the larger one keeps at least 2.4 m above the person.

## History

- 2026-12-09: a note from web research added.
- Entered 2026-12-09 from the roadmap's register (state then: guards to choose; drone to weigh).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
