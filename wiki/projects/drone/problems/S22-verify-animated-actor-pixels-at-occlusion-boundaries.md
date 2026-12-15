---
title: >-
  S22: Verify animated actor pixels at occlusion boundaries
category: projects
tags: [drone, problem, simulator]
node: problem
id: S22
area: simulator
status: done
track: software
found_in: R036
sources:
  - "conversation"
created: 2026-12-13T04:39:52Z
updated: 2026-12-13T04:44:20Z
summary: >-
  Verify animated actor pixels at occlusion boundaries
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# S22: Verify animated actor pixels at occlusion boundaries

## Problem and evidence

[[projects/drone/findings/finding-175-gazebo-visibility-fixtures-reproduce-clear-and|175]] shows visible limbs at 22.500 s under a full body-grid cover label and at the frame edges under a torso-outside label. The geometric states can locate an event window. Pixel truth is needed to compare detectors and clothing cues at its boundaries.

## Fix

Probe the installed Gazebo segmentation camera with the same actor, lens, pose and times as the verified controls. Record whether it labels the animated mesh and respects occluders. If that path cannot identify the actor, retain a small set of manually reviewed boundary frames and test a project-owned visibility pass before using pixel-derived outcomes.

## Test and pass mark

Compare same-time RGB and visibility frames. Verify the visible actor at 20.752 s, full obstruction at 22.252 s and the exposed animation at 22.500 s. Include the absent control and at least one torso-outside frame with a visible limb. Keep geometry, visible pixels and detector proposals in separate fields. Mark any unsupported actor or unverified frame explicitly.

## History

- 2026-12-12 — Observed in [[projects/drone/rounds/R036-verify-fixed-camera-visibility-controls-against-gazebo|R036]]. Prioritized because the proxy cannot establish pixel-level coverage for the next visibility scenes.
- 2026-12-12 — [[projects/drone/rounds/R037-probe-timestamped-gazebo-segmentation-on-animated-actors|R037]] started an opt-in semantic probe. The locally installed Gazebo example supplies the segmentation SDF pattern.
- 2026-12-12 — R037 verified all sampled boundaries, the absent control and 34 byte-identical RGB frames. Accepted the mask tool for fixture scoring. See [[projects/drone/findings/finding-176-gazebo-semantic-labels-resolve-the-animated|176]].
