---
title: >-
  D5: The node cuts crops differently from training
category: projects
tags: [drone, problem, data]
node: problem
id: D5
area: data
status: done
lane: replay
track: software
blocked_by: "H11"
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-18T08:23:07Z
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

**Status:** done (the cut is matched; 192 px measured and not taken up) · **Area:** data · **Tested first in:** replay · **Who:** software (an agent can close it)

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
- 2026-12-10 05:00: the test written under Test passed for 128 px: on 100 detector boxes (34-263 px) of version 3.2 test stills the node's crop (`node/src/crop_check.cpp`, `ShirtClassifier::cut`) differs from the training square scaled by the classifier's own loader by 0.06 levels of 255 on average, with the grey padding in the same pixels (99.7%); `tools/audit/crop_check.py`, output `tools/audit/results/2026-12-10/crop_check_d5.txt`. A shared function across C++ and Python is not possible; this check stands in for it. Left: 192 px, with the version 3.5 pilot's model.
- 2026-12-17, 12:55: status waiting for the Pi (H11 row 9): everything an agent can do on the stills there are is done (findings 224 to 235).

- 2026-12-18: the time at 192 px measured on the Pi ([[projects/drone/findings/finding-238-the-whole-chain-runs-over-the|finding 238]]): 40 ms a person in the node against 27, outside the 71 ms between pictures with two people about, and no better on the real clips. **The node stays at 128 px. Closed.**

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- 2026-12-17, 16:13: on the node's whole chain on the real clips version 3.2's run 1 at 192 px is level with today's 128 px model (70.8% on the wearer and 34 s on others, against 67.7% and 29 s; [[projects/drone/findings/finding-235-on-the-drones-whole-chain-no|finding 235]]); the size waits only for its time on the Pi (H11 row 9).
