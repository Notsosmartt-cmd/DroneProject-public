---
title: >-
  S20: Compare landscape and as-built camera profiles on matched courses
category: projects
tags: [drone, problem, simulator]
node: problem
id: S20
area: simulator
status: done
track: software
sources:
  - "conversation"
created: 2026-12-13T04:06:27Z
updated: 2026-12-13T04:33:38Z
summary: >-
  Compare landscape and as-built camera profiles on matched courses
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# S20: Compare landscape and as-built camera profiles on matched courses

## Problem and evidence

The landscape baseline in [[projects/drone/rounds/R034-score-framing-with-the-captured-camera-and|R034]] completed five normal courses and three crossing courses. Historical crossing results used different optics and timing. This leaves uncertainty about the effect of the camera profile under the current runner.

## Fix

Run the same five seeds in the same two courses with the as-built upright portrait profile. Keep the node build, controller, sensors, timing and starting conditions fixed. Report frame geometry from the manifests. Use the landscape captures as the control.

## Test and pass mark

Verify the runner applies the camera to both the simulator and the vision box projection. Compare only pairs with expected camera and camera-model file changes. Report starts, course outcome, full and restricted frame counts, and loss-window truth per seed. Preserve failures and verify that a changed seed or software build rejects the match. Record whether the camera package improves the screening results and what remains unresolved.

## History

- 2026-12-12 — [[projects/drone/rounds/R035-compare-the-as-built-camera-with-the|R035]] closed the comparison. All ten pairs scored with camera-only differences. Both profiles finished every normal run. Portrait finished all five crossing runs and landscape finished three. Adopted the portrait reference for the visibility suite.
- 2026-12-12 — [[projects/drone/rounds/R035-compare-the-as-built-camera-with-the|R035]] started the matched portrait series and added the camera-only comparator. The landscape stop windows have timestamped pose projections as a control.

- 2026-12-12 — Opened after R034.
