---
title: >-
  D13: The measured camera look is not in training or in the video tests
category: projects
tags: [drone, problem, data]
node: problem
id: D13
area: data
status: found
track: software
found_in: the flight and footage review of 2026-12-15
sources:
  - "conversation"
created: 2026-12-15T17:06:10Z
updated: 2026-12-15T17:06:10Z
summary: >-
  The measured camera look is not in training or in the video tests
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# D13: The measured camera look is not in training or in the video tests

## Problem and evidence

The AI Camera's look is measured ([[projects/drone/findings/finding-156-the-real-cameras-look-measured-and|finding 156]]): edges 2.76 px wide against 1.58 px in the renders, less noise than the renders draw, darker shadows and stronger contrast. A filter that gives a picture this look exists (`tools/camera_look.py`) and is used in one place, the turned detector's score (`tools/imx500/score_turned.py`). The classifier's training crops, the two video test sets and the crops the node cuts in Gazebo do not pass through it, so every score so far is on pictures sharper and flatter than the drone will see.

## Fix

No render is needed. The filter as an augmentation in a training recipe (softness, the brightness curve, noise by gain); the video test sets scored a second time through the filter, the sets themselves unchanged; the filter never applied twice. The simulated camera's noise is [[projects/drone/problems/S5-the-cameras-noise-is-not-measured|S5]].

## Test and pass mark

Five seeds at 192 px with and without the augmentation, the same recipe otherwise: targets found at 2% wrong accepts on the filtered video test not lower than on the plain one, reported with the real-crop and solo-grid tables.

## History

- Found 2026-12-15 while the work order was checked against the flight and footage review. Not weighed against the list yet.
- 2026-12-17: row A5 of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]], written at the owner's request; not approved yet.
