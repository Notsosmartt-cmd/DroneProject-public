---
title: >-
  S30: The Gazebo figure's shirt is half as bright and far more saturated than the real one
category: projects
tags: [drone, problem, simulator]
node: problem
id: S30
area: simulator
status: found
track: software
found_in: the flight and footage review of 2026-12-15
sources:
  - "data/real-footage-review-2026-12-15/real_vs_render.txt"
created: 2026-12-15T17:29:30Z
updated: 2026-12-15T17:29:30Z
summary: >-
  The Gazebo figure's shirt is half as bright and far more saturated than the real one
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# S30: The Gazebo figure's shirt is half as bright and far more saturated than the real one

## Problem and evidence

In 28 pictures from the Gazebo camera the figure's shirt reads: hue 224 degrees, saturation 90%, brightness 22%, light-to-dark inside the cloth 13%. The real shirt in 68 labelled crops: 222 degrees, 57%, 43%, 27% ([[projects/drone/findings/finding-203-the-real-footage-shows-the-renders|finding 203]]). The hue is right; the cloth is half as bright, far more saturated and half as shaded. Gazebo cannot rank shirt classifiers ([[projects/drone/findings/finding-109-gazebo-cannot-rank-shirt-classifiers|finding 109]]); a shirt that looks this different may be part of why. One world and one light were measured.

## Fix

A first idea, not started: the figure's material and texture in `sim/gazebo/export_shirt_person.py` (a brighter, less saturated base colour; diffuse against ambient light) and the world's light in `sim/gazebo/make_world.py`, in a world with a name of its own so the present worlds stay for comparison. The cloth is measured on the Gazebo camera's pictures with the script of finding 200.

## Test and pass mark

In the textured follow world by day, the cloth's brightness and saturation in the camera's pictures inside the real crops' middle half (32 to 49% and 52 to 75%). The follow baseline flown again on the new figure: the lock comes no later and holds no less.

## History

- Found 2026-12-15 while the real footage was compared with the renders and the Gazebo figure. Not weighed against the list yet.

