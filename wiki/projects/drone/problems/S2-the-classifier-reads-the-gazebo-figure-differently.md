---
title: >-
  S2: The classifier reads the Gazebo figure differently from the renders
category: projects
tags: [drone, problem, simulator]
node: problem
id: S2
area: simulator
status: done
lane: Gazebo
relationships:
  - target: "[[projects/drone/findings/finding-079-in-closed-loop-with-the-people]]"
    type: derived_from
  - target: "[[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not]]"
    type: derived_from
track: software
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T09:59:38Z
summary: >-
  The classifier reads the Gazebo figure differently from the renders at the same size: its back "not target" 62-85% against 20-27% (findings 79, 80). Suspects: one 1024 px image for the whole body with the shirt in small islands on black, a default material and no tone curve, the 
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# S2: The classifier reads the Gazebo figure differently from the renders

**Status:** done (whole-person classifier) · **Area:** simulator · **Tested first in:** Gazebo · **Who:** software (an agent can close it)

## Problem and evidence

The classifier reads the Gazebo figure differently from the renders at the same size: its back "not target" 62-85% against 20-27% (findings 79, 80). Suspects: one 1024 px image for the whole body with the shirt in small islands on black, a default material and no tone curve, the plain-shape worlds

**2026-12-10 ([[projects/drone/rounds/R008-the-node-cuts-the-classifiers-crop-as|R008]], [[projects/drone/findings/finding-086-the-node-cut-the-classifiers-crop|finding 86]]):** the back views came from the node's crop, not from the figure: with the same cut the Gazebo figure's back reads "can't tell" on 96-99% of frames, as the renders' do. Left to compare: side views (15% "not target" on the round R001 recording with the stock camera, 0% in round R008 with the profile camera) and fronts beyond 15 m.

## Fix

The figure test: one pose, 12 headings, 3 distances, 2 heights, made three ways (Blender with the training materials; Blender with the Gazebo figure; Gazebo), each crop scored by the classifier with the shirt's colour and the lettering's sharpness. Then the fixes one at a time: the shirt on its own 2048-4096 px image with the padding filled, a cloth material, the sun and exposure matched

## Test and pass mark

In every view and distance group the classifier's answers within 10 points of the Blender crops; backs "not target" 25% at most; far fronts 85% or more

## History

- Entered 2026-12-09 from the roadmap's register (state then: not built).
- 2026-12-10: narrowed by round R008. The figure test is still worth making for side views at small sizes and far fronts; the shirt's texture is no longer the suspect for the back.
- 2026-12-10: closed for the whole-person classifier on the evidence flown since the crop fix, against the pass marks above: backs called "not target" 0% (R009-R011 hover sets, 175-219 s of back view each; mark 25% at most); fronts 98% target and sides 100% at 7-9 m, against the renders' 95% and 86-97% at the same sizes (finding 85; mark within 10 points); fronts beyond 15 m 87-88% target in the ladder sets (lad_r9, lad_r6_near, lad_r2_near, finding 81; mark 85%). The three-way figure test was not needed. Still open elsewhere: the torso crop reads the figure's back as "not target" about twice as often as the renders' (finding 94, C21).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- Evidence: [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]], [[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not|finding 80]]
