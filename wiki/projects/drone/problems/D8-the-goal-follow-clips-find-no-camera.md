---
title: >-
  D8: The goal-follow clips find no camera place in Desert Highway
category: projects
tags: [drone, problem, data]
node: problem
id: D8
area: data
status: done
track: software
sources:
  - "conversation"
created: 2026-12-11T00:28:18Z
updated: 2026-12-11T06:38:43Z
summary: >-
  The goal-follow clips find no camera place in Desert Highway
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# D8: The goal-follow clips find no camera place in Desert Highway

## Problem and evidence

Video test set 2 (problem C6) puts four of its eight clips in Desert Highway; on 2026-12-10 the place search (`env_video.py`, 6,000 tries) found no camera place for the close crossing and the back hold there, both at the goal follow (2.5 m behind, 2 m up). The close crossing was moved to Summer Garden before any frame was rendered; the back hold, the turn-back and the walk-away at 9 m are still set in Desert Highway.

## Fix

Find why the search rules out every place in that scene at this geometry (the road, the slope, the camera's height over the ground, the people's paths), fix the search or move the clips to another test-only scene, before any of them is rendered.

## Test and pass mark

All eight clips planned and rendered; the set's README lists each clip's scene.

## History

- 2026-12-10 19:15: entered from the render of video test set 2 (C6); the back hold's earlier failure was a progress file of NUL bytes left by the PC's stop at 03:18, now handled.
- 2026-12-11 01:38: done. The cause was the camera search's 2.0 m clearance rule (finding 113); with 1.2 m every clip planned and all eight rendered (3,120 frames). The back-hold, turn-back and walk-away clips stay in Desert Highway; the close crossing is in Summer Garden. One truth file of the snow clip was cut off by the PC's stop at 01:19 and its 15 frames were rendered again.
