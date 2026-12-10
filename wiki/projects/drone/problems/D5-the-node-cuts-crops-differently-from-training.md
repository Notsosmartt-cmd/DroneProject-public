---
title: >-
  D5: The node cuts crops differently from training
category: projects
tags: [drone, problem, data]
node: problem
id: D5
area: data
status: in-progress
lane: replay
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T06:06:33Z
summary: >-
  The node cuts crops at 128 px from the centre; training pads the square; 192 px is the size to carry forward (roadmap step 3)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# D5: The node cuts crops differently from training

**Status:** in progress (the cut is matched; one shared function and 192 px left) · **Area:** data · **Tested first in:** replay · **Who:** software (an agent can close it)

## Problem and evidence

The node cuts crops at 128 px from the centre; training pads the square; 192 px is the size to carry forward (roadmap step 3)

**2026-12-10 ([[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]], [[projects/drone/findings/finding-086-the-node-cut-the-classifiers-crop|finding 86]]):** the node cut the box plus a margin scaled to the shorter side and kept the middle, which shows the hips and the bottom of the shirt of a standing person. On one recording the back view read "not target" on 54% of frames with that cut and 0% with training's cut. The node now cuts as training does (`classifier_crop = padded`, the default).

## Fix

One cutting function for training, scoring and the node; 192 px in the node

## Test and pass mark

The node and the scorer cut the same 100 boxes to the same pixels; the Pi's time per crop inside the frame budget

## History

- Entered 2026-12-09 from the roadmap's register (state then: not built).
- 2026-12-10: the node's cut matched to training's in round R008 (adopted). Left: one cutting function shared by training, scoring and the node, a test that both cut 100 boxes to the same pixels, and 192 px in the node with its time on the Pi.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
