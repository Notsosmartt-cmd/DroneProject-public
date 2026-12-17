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
updated: 2026-12-10T09:59:14Z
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

- 2026-12-12 — [[projects/drone/findings/finding-170-wide-hue-jitter-did-not-improve|170]] added a paired five-seed comparison on the new reference subset. Better mean ranking at matched false acceptance did not translate to higher target acceptance at the saved validation thresholds.

- Entered 2026-12-09 from the roadmap's register (state then: idea).
- 2026-12-10: [[projects/drone/findings/finding-095-wider-hue-jitter-in-training-gives|finding 95]]: the reference clips' backs accepted 45% -> 64% with a wider hue jitter, the renders' tests 2-4 points; the classifier is somewhat sensitive to the exact shade.
- 2026-12-15: measured on the real reviewed crops: the cloth's hue matches the renders within 4 degrees, but the rendered cloth is a third darker and flatter ([[projects/drone/findings/finding-200-in-the-real-crops-the-shirts|finding 200]]).
- 2026-12-17 ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]): on the real photos the cloth's hue shows no effect on misses, its brightness the strongest; read the other way, the model may be reading the rendered cloth's brightness more than its shade. T7 of [[projects/drone/plan/training-tests|the training tests]] tests it.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not|finding 80]]
