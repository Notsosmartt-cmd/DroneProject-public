---
title: >-
  S23: Verify tree cover against the animated actor mask
category: projects
tags: [drone, problem, simulator]
node: problem
id: S23
area: simulator
status: done
track: software
sources:
  - "conversation"
created: 2026-12-13T04:44:28Z
updated: 2026-12-13T04:47:26Z
summary: >-
  Verify tree cover against the animated actor mask
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# S23: Verify tree cover against the animated actor mask

## Problem and evidence

[[projects/drone/rounds/R037-probe-timestamped-gazebo-segmentation-on-animated-actors|R037]] verified semantic masks against RGB for a solid post. The tree models use baked textures and foliage. RGB and semantic occlusion may differ at gaps and branch edges.

## Fix

Use the existing exported pine mesh in a controlled version of the clear world. Freeze the camera, actor and lighting. Save exact RGB/semantic pairs for the original and tree scenes, and check rendered optical cover against the mask. Keep the renderer and collision geometry outside each other's acceptance claims.

## Test and pass mark

Show the actor approaching, passing behind and reappearing past the tree. Record actor pixel counts by timestamp relative to the clear control and inspect agreement near foliage and trunk boundaries. Document any mask disagreement, including evidence of transparent foliage behaving differently in the two render passes.

## History

- 2026-12-12 — Opened as the next visibility test in the [[projects/drone/plan/gazebo-simulation-execution|simulator plan]] after R037.
- 2026-12-12 — [[projects/drone/rounds/R038-compare-tree-occlusion-against-the-clear-semantic|R038]] prepared the matched pine fixture and clear capture.
- 2026-12-12 — R038 verified the matched tree fixture. Eight pairs showed cover, and all 17 pine masks fit within the corresponding clear masks. Adopted for optical visibility screening only.
