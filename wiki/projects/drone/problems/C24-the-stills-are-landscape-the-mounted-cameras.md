---
title: >-
  C24: The stills are landscape; the mounted camera's picture, turned upright, is portrait
category: projects
tags: [drone, problem, data]
node: problem
id: C24
area: data
status: found
track: software
found_in: R030
sources:
  - "conversation"
created: 2026-12-12T06:13:34Z
updated: 2026-12-12T06:13:34Z
summary: >-
  The stills are landscape; the mounted camera's picture, turned upright, is portrait
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# C24: The stills are landscape; the mounted camera's picture, turned upright, is portrait

**Status:** found (2026-12-12; a data candidate, waits for a data version the owner agrees to, `docs/DATA_POOLS.md`) · **Area:** data · **Who:** software.

## Problem and evidence

The renders draw 4:3 landscape stills with the horizontal field of view taken from 63 to 69 degrees (`sim/shirt_render/camera_model.py`), and **aim the camera at the person** (`aim(cam, eye, target)` in `env_common.py`), so a mount tilt is not an input to the stills. The camera as mounted is rolled 90 degrees ([[references/drone-camera-mount-as-built]]): once the node turns the picture upright (F10) it is 960 by 1280, **52.2 degrees across and 66.3 up and down**, tilted about 22 degrees down ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]). The person is the same size in pixels (the same lens), but the picture's context differs: sideways it holds a third less of the world, so a close wearer is cut by the left and right edges far more often (the cut-off share of the stills, C19, is aimed at landscape edges), and above and below it holds more floor and sky. The detector letterboxes the picture into a square, so a portrait picture pads the sides instead of the top and bottom.

## Fix

In a later data version, render the stills (or a share of them) as 3:4 portrait with the horizontal view drawn from 49 to 55 degrees, the cut-off aimed at the left and right edges; keep the aim-at-the-person rule, and keep a spread of viewing elevations that includes the follow's own (about 21 degrees down on the person's middle at 2.5 m behind and 2 m up, which the stills' grid does not hold: C13). The tilt is not a training parameter; a tilt of 22 or 25 degrees only moves where the person sits in the picture, which the aiming already varies.

## Test and pass mark

Score a model trained with the portrait share on the video test sets turned to portrait (`tools/imx500/score_imx_video.py --rot` and a portrait cut of set 2), against the same model trained on landscape only: the wearer's recall and the wrong accepts at 0-6 m not worse, and better on clips where the wearer is cut by the side edges. Never as a new data version on its own: it goes in the next bundle the owner agrees to.

## History

- 2026-12-12 — [[projects/drone/findings/finding-172-saved-render-framing-underrepresents-the-edges|172]] measured the potential side cuts on saved metadata and checked five matched Gazebo seeds. On these courses vertical edge events dominated in both profiles. The pilot should test both axes before weighting the portrait stills toward side cuts.

- 2026-12-12: logged while answering whether 22 degrees should be the standard for simulation and training. Related: [[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]], [[projects/drone/problems/S15-the-simulated-camera-is-not-the-one|S15]], [[projects/drone/problems/C13-near-views-for-the-follow-goal|C13]].
