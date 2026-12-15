---
title: >-
  R039: Measure alternate-print foreground cover with separate actor masks
category: projects
tags: [drone, round, simulator]
node: round
id: R039
seq: 39
kind: simulator
status: done
call: adopted
prev: "[[projects/drone/rounds/R038-compare-tree-occlusion-against-the-clear-semantic]]"
next: "[[projects/drone/rounds/R040-audit-recorded-moving-camera-look-alike-identity]]"
sources:
  - "conversation"
created: 2026-12-13T04:47:55Z
updated: 2026-12-13T04:51:42Z
summary: >-
  Measure alternate-print foreground cover with separate actor masks
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# R039: Measure alternate-print foreground cover with separate actor masks

## What changes and why

Add the local alternate-print actor at 2.7 m from the fixed camera. Mirror and scale the target's lateral path for the foreground actor. Keep the original target path and render settings fixed. Label each actor separately and compare against the captured clear semantic baseline.

## How it is judged

Witness clear views before and after overlap. Measure the visible foreground share of the target-only bounding box and the remaining target pixels. Check exact capture timestamps and report whether the foreground share exceeds the crop pipeline's 20% screen. The sample measures rendered overlap and does not run the controller.

## What ran

`foreground_fixture.py` derived the world from the clear control, reusing the existing alternate-print mesh. `gz sdf -k` accepted it. The guarded Gazebo capture saved 17 exactly paired RGB and semantic images. The RTX audit reused the Blender preparation functions for pixel overlap and IoU and applied the production detector size, confidence and box-association rule to both sequences.

## Results

The two masks separate before and after the crossing, and the foreground partly covers the target at the center. Two frames exceeded 20% foreground occupancy in the clear reference target box. Their actual matched detector boxes stayed below 20%. The crossing run had 16/17 matched target boxes against 17/17 clear. The missed target was a foot at the frame edge after the two people had separated. See [[projects/drone/findings/finding-178-a-foreground-look-alike-can-remove|178]] for the measures and grounded comparisons.

## Call

Adopt the alternate-print crossing as a perception fixture. Record baseline-box overlap, detection-box overlap and target misses separately. A moving-camera replay is required to measure identity switches or recovery of the controller.

## Problems touched

[[projects/drone/problems/S24-verify-foreground-actor-overlap-with-distinct-gazebo|S24]].

## Outputs

Derived SDF and hashes in `sim/flights/s24_foreground_fixture/`. Images, score CSVs and the labelled review sheet in `sim/flights/s24_foreground/`. The control is `sim/flights/s23_clear/`.
