---
title: >-
  R038: Compare tree occlusion against the clear semantic baseline
category: projects
tags: [drone, round, simulator]
node: round
id: R038
seq: 38
kind: simulator
status: done
call: adopted
prev: "[[projects/drone/rounds/R037-probe-timestamped-gazebo-segmentation-on-animated-actors]]"
next: "[[projects/drone/rounds/R039-measure-alternate-print-foreground-cover-with-separate]]"
sources:
  - "conversation"
created: 2026-12-13T04:45:00Z
updated: 2026-12-13T04:47:55Z
summary: >-
  Compare tree occlusion against the clear semantic baseline
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# R038: Compare tree occlusion against the clear semantic baseline

## What changes and why

Insert the existing exported pine as a visual-only mesh in the clear control. Place it at the same camera-forward distance as the post. Use a scale of 0.55 to place the lowest branches within the actor's projected height. Preserve the actor path and camera and pair captures with semantic actor masks.

## How it is judged

Validate the derived SDF and check source and asset hashes. Compare the same-time clear and tree frames across the central crossing. Require the masks to agree with RGB on the clear and partial views inspected. Record any foliage or trunk edge mismatch. This fixture measures optics only.

## What ran

`tools/sim_lab/tree_fixture.py` composed the derived world from the existing clear scene and pine export. `gz sdf -k` accepted it. XML comparison verified that only the world name and inserted visual model changed. Both guarded 4 Hz captures completed, with 17 timestamp-paired semantic and RGB frames each. The clear RGB frames byte-matched the R036 control.

## Results

Eight pairs show reduced actor pixels with the pine. At peak cover the actor retained 9,951 of 17,025 clear pixels. Every pine actor mask fit within its exact-time clear mask. The pictured transitions and overlays agreed at the five inspected samples, including narrow gaps beside the trunk. Finding [[projects/drone/findings/finding-177-pine-foliage-and-trunk-cause-partial|177]] records the measures and scope.

## Call

Adopt the tree fixture for partial optical-cover tests. Keep a separately labelled foreground-person case for actor overlap. The tree mesh has no collision geometry in this fixture.

## Problems touched

[[projects/drone/problems/S23-verify-tree-cover-against-the-animated-actor|S23]].

## Outputs

Derived world in `sim/flights/s23_tree_fixture/`. Paired captures in `sim/flights/s23_clear/` and `sim/flights/s23_tree/`.

Use `matched_actor_pixels.csv` and `tree_mask_review.jpg` in the tree capture for the comparisons.
