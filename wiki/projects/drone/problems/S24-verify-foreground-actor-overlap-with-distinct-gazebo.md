---
title: >-
  S24: Verify foreground actor overlap with distinct Gazebo labels
category: projects
tags: [drone, problem, simulator]
node: problem
id: S24
area: simulator
status: done
track: software
sources:
  - "conversation"
created: 2026-12-13T04:47:26Z
updated: 2026-12-13T04:50:32Z
summary: >-
  Verify foreground actor overlap with distinct Gazebo labels
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# S24: Verify foreground actor overlap with distinct Gazebo labels

## Problem and evidence

The solid and tree fixtures verify cover from objects. A similar shirt crossing in front introduces a second identity in the target box. The prior [[projects/drone/problems/L13-a-walk-in-takeover-during-the-print|L13]] results show why a detector box alone cannot represent the wearer.

## Fix

Add the local alternate-print actor as a foreground crossing in the verified clear world. Keep target motion and camera unchanged. Compare separate semantic masks with the target-only control. Measure visible foreground pixels in the original target box and record how much of the target is visible.

## Test and pass mark

Witness separated, overlapping and separated frames, confirm both actor labels against image pixels, and report whether the foreground person crosses the existing 20% crop-overlap threshold. Use the fixture as perception evidence. Controller identity switches require a separate replay with the controller enabled.

## History

- 2026-12-12 — Opened after the tree-cover verification in [[projects/drone/rounds/R038-compare-tree-occlusion-against-the-clear-semantic|R038]].
- 2026-12-12 — [[projects/drone/rounds/R039-measure-alternate-print-foreground-cover-with-separate|R039]] verified distinct masks and measured both overlap denominators. Two reference boxes exceeded 20%. The matched detector boxes remained under the threshold, and one target match disappeared at the edge after the crossing.
