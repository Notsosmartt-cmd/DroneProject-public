---
title: >-
  Finding 177: Pine foliage and trunk cause partial actor cover in Gazebo
category: projects
tags: [drone, finding, audit]
node: finding
id: 177
number: 177
status: recorded
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T04:47:06Z
updated: 2026-12-13T04:47:06Z
summary: >-
  Pine foliage and trunk cause partial actor cover in Gazebo
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 177: Pine foliage and trunk cause partial actor cover in Gazebo

## What was found

The project's exported pine hid part of the animated wearer in 8 of 17 matched frames. The largest drop was at 22.252 s, from 17,025 to 9,951 visible actor pixels, a 41.6% reduction. In the images, the trunk and low branches crossed the wearer's outline. All 17 masks in the pine scene were subsets of the clear masks at identical timestamps. Five inspected RGB comparisons and overlays showed the expected clear, partially covered and reappearing actor.

## Record

[[projects/drone/rounds/R038-compare-tree-occlusion-against-the-clear-semantic|R038]] added only the scaled pine visual to the clear SDF. GZ SDF validation passed. Both guarded captures completed. The raw pairs are under `sim/flights/s23_clear/` and `sim/flights/s23_tree/`. The tree folder contains `matched_actor_pixels.csv` and `tree_mask_review.jpg`. The fixture covers one tree mesh, one angle and a fixed camera.

## Leads to

Use the pine as a partial-cover scene for perception checks. A separate scene with a foreground person needs distinct actor labels, and a flying course needs its own clearance and collision geometry.
