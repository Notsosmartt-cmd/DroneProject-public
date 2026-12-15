---
title: >-
  Finding 176: Gazebo semantic labels resolve the animated actor boundary
category: projects
tags: [drone, finding, audit]
node: finding
id: 176
number: 176
status: recorded
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T04:43:43Z
updated: 2026-12-13T04:43:43Z
summary: >-
  Gazebo semantic labels resolve the animated actor boundary
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 176: Gazebo semantic labels resolve the animated actor boundary

## What was found

Gazebo's semantic sensor labelled the animated actor and the occluding post independently. At 20.752 s the actor had 20,041 visible pixels. At 22.252 s that count reached zero. At 22.500 s the exposed hand and shoe contained 1,600 actor pixels while the body grid still reported full cover. At 24.500 s the visible foot contributed 375 pixels beyond the torso-projection boundary. The post remained labelled throughout the sampled pass. All 17 absent-scene maps were unlabelled throughout.

## Record

[[projects/drone/rounds/R037-probe-timestamped-gazebo-segmentation-on-animated-actors|R037]] recorded 34 same-timestamp RGB and label pairs at 960 × 1280. The guarded post and absent probes used the same camera as R036. Every RGB frame matched the corresponding RGB-only capture byte for byte. `sim/flights/s22_post_probe/` and `sim/flights/s22_absent_probe/` contain the PPMs and `pixels.csv`. `sim/flights/s22_post_probe/actor_mask_review.jpg` shows the four checked times.

## Leads to

Keep pixel counts beside the geometry and detector results in harder simulator scenes. Entity labels cover the actor mesh. Clothing print visibility still requires print-specific masks or review.
