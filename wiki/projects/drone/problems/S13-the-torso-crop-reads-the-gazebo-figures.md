---
title: >-
  S13: The torso crop reads the Gazebo figure's back as not target twice as often
category: projects
tags: [drone, problem, simulator]
node: problem
id: S13
area: simulator
status: dropped
track: software
found_in: 2026-12-10
sources:
  - "conversation"
created: 2026-12-11T00:28:19Z
updated: 2026-12-11T10:05:35Z
summary: >-
  The torso crop reads the Gazebo figure's back as not target twice as often
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# S13: The torso crop reads the Gazebo figure's back as not target twice as often

## Problem and evidence

Finding 94: the torso classifier (shoulders to hips, used when the shirt classifier is unsure) reads the Gazebo figure's back as "not target" about twice as often as the renders' backs. Problem S2 closed this for the whole-person crop only. In the follow rounds the lock held anyway (R014, R020, R021).

## Fix

The figure test of S2 for the torso crop: the same pose and headings in Blender and in Gazebo, scored by the torso classifier; then the shirt texture, material and light of the Gazebo figure matched where it differs.

## Test and pass mark

Torso backs "not target" in Gazebo within 10 points of the renders.

## History

- 2026-12-10: entered from finding 94 and the review of S2 (finding 109).
- 2026-12-11 05:20: dropped. With the adopted stack (the torso classifier consulted only when the shirt classifier is unsure) the wearer's back reads "not target" on 0% of frames in every Gazebo round since R025 (hover: 131-217 s of back view per set, R025b, R027, R027b, R028; follow: 287-478 s, R025, R026), and "target" on 48% of the follow's back views, where the torso classifier decides. The torso crop's reading of the figure (finding 94) no longer reaches the lock, so a figure test would change nothing that flies. Reopen if a round shows back views called "not target".
