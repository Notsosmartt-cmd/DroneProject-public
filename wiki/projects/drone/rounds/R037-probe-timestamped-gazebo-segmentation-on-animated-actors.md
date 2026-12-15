---
title: >-
  R037: Probe timestamped Gazebo segmentation on animated actors
category: projects
tags: [drone, round, simulator]
node: round
id: R037
seq: 37
kind: simulator
status: done
call: adopted
prev: "[[projects/drone/rounds/R036-verify-fixed-camera-visibility-controls-against-gazebo]]"
next: "[[projects/drone/rounds/R038-compare-tree-occlusion-against-the-clear-semantic]]"
sources:
  - "conversation"
created: 2026-12-13T04:41:10Z
updated: 2026-12-13T04:45:00Z
summary: >-
  Probe timestamped Gazebo segmentation on animated actors
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# R037: Probe timestamped Gazebo segmentation on animated actors

## What changes and why

Add an opt-in semantic sensor to the existing fixed-camera tool, sharing the RGB pose, lens, resolution and physics clock. Use the installed Gazebo Label system to mark the animated target and the post separately. Start with the second crossing in R036.

## How it is judged

Join RGB and semantic frames by their simulation timestamps. Require the post to serve as a positive label control. The actor mask should remain visible before the post, vanish at 22.252 s, and retain its exposed hand or shoe around 22.500 s. Check the visible leg at the frame edge, a clean absent run, and output parity with labels disabled.

## What ran

`figure_view.py` gained the opt-in `--segmentation` and `--label` switches. The two guarded probes captured the post and absent worlds on the same 20.5–24.75 s window at 4 Hz. The post and animated actor had separate semantic IDs. The absent control used the same semantic camera without entity labels. `score_masks.py` counted pixels and checked exact timestamp and RGB parity. Giving it only the actor class on the two-class capture correctly failed.

## Results

Each probe yielded 17 RGB and semantic pairs. All 34 RGB images byte-matched the corresponding R036 RGB-only files. The post probe had a labelled actor at the verified visible times, no actor pixels at 22.252 s, and a visible hand and shoe at 22.500 s. The semantic mask also showed a foot at the image edge when the torso was outside. All absent maps had only the unlabelled value. See [[projects/drone/findings/finding-176-gazebo-semantic-labels-resolve-the-animated|176]].

## Call

Adopt semantic actor masks for opt-in fixed-camera visibility measurements. Keep the RGB-only flight baseline and geometry proxy available. The class identifies actor pixels and does not distinguish sleeve lettering or other garment regions.

## Problems touched

[[projects/drone/problems/S22-verify-animated-actor-pixels-at-occlusion-boundaries|S22]].

## Outputs

Captures and `pixels.csv` in `sim/flights/s22_post_probe/` and `sim/flights/s22_absent_probe/`. The annotated review is `sim/flights/s22_post_probe/actor_mask_review.jpg`. Reproduction commands are in `tools/sim_lab/README.md`.
