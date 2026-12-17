---
title: >-
  C24: The stills are landscape; the mounted camera's picture, turned upright, is portrait
category: projects
tags: [drone, problem, data]
node: problem
id: C24
area: data
status: done
track: software
found_in: R030
blocked_by: ""
taken_into: "3.6"
verdict_for: "3.6"
sources:
  - "conversation"
created: 2026-12-12T06:13:34Z
updated: 2026-12-17T15:29:21Z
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

**Status:** done (tall stills since version 3.6; verdict 2026-12-17) · **Area:** data · **Who:** software.

## Problem and evidence

The renders draw 4:3 landscape stills with the horizontal field of view taken from 63 to 69 degrees (`sim/shirt_render/camera_model.py`), and **aim the camera at the person** (`aim(cam, eye, target)` in `env_common.py`), so a mount tilt is not an input to the stills. The camera as mounted is rolled 90 degrees ([[references/drone-camera-mount-as-built]]): once the node turns the picture upright (F10) it is 960 by 1280, **52.2 degrees across and 66.3 up and down**, tilted about 22 degrees down ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]). The person is the same size in pixels (the same lens), but the picture's context differs: sideways it holds a third less of the world, so a close wearer is cut by the left and right edges far more often (the cut-off share of the stills, C19, is aimed at landscape edges), and above and below it holds more floor and sky. The detector letterboxes the picture into a square, so a portrait picture pads the sides instead of the top and bottom.

## Fix

In a later data version, render the stills (or a share of them) as 3:4 portrait with the horizontal view drawn from 49 to 55 degrees, the cut-off aimed at the left and right edges; keep the aim-at-the-person rule, and keep a spread of viewing elevations that includes the follow's own (about 21 degrees down on the person's middle at 2.5 m behind and 2 m up, which the stills' grid does not hold: C13). The tilt is not a training parameter; a tilt of 22 or 25 degrees only moves where the person sits in the picture, which the aiming already varies.

## Test and pass mark

Score a model trained with the portrait share on the video test sets turned to portrait (`tools/imx500/score_imx_video.py --rot` and a portrait cut of set 2), against the same model trained on landscape only: the wearer's recall and the wrong accepts at 0-6 m not worse, and better on clips where the wearer is cut by the side edges. Never as a new data version on its own: it goes in the next bundle the owner agrees to.

## Plan

Row 6 of version 3.6. **Needs:** row 2's rule.

**Change:** `sim/shirt_render/env_render.py` (`--portrait alternate`, the cut-off's edges), `sim/shirt_render/batch_sizes.py` (smaller chunks for this version), `sim/shirt_render/prepare_v3.py` (one index column).
**Leave alone:** `sim/shirt_render/camera_model.py`; it already takes the picture's width and lens from its caller.

**Steps**

1. **One shape for each Blender run.** The picture's size is fixed when a run starts (`--res`, and the weather is built with it), so changing it still by still would touch much more code. With `--portrait alternate`, every second chunk of stills is tall: 1008 x 1344 and 49 to 55 degrees across. Chunks of 12 or 13 stills, so every place, the test places too, gets both shapes.
2. **The lens.** Blender applies the view angle to the longer side. Set the camera to fit the width (`sensor_fit = "HORIZONTAL"`) so that 52 degrees is the width. *Check:* a person at the same distance is within 2% of the same height in pixels in both shapes.
3. **The cut-off** (`--cutoff`): work out the half-width and half-height from the width's angle in both shapes, and add the top edge to left, right and bottom. Version 3.5's cuts never used the top.
4. Write `shape` (landscape or portrait) and `cutoff` into the still's record, and from there into `crops/index.csv`, so a recipe can filter on them.
5. **Paired stills first:** one seed in both shapes, 6 pairs, two of them cut at a side. *Check:* the label of every cut person agrees with the picture at 128 px.
6. Score on the video test sets turned to portrait (`tools/imx500/score_imx_video.py`, `--rot`, and a portrait cut of set 2).

**If it fails:** labels of cut people wrong: check the crop's padding before the rule. Portrait worse at 0-6 m: take the tall stills out by recipe; if that restores it, the row is out.

Order and commands: [[projects/drone/plan/data-version-3-6-build|the build order of version 3.6]].

## History

- 2026-12-12 — [[projects/drone/findings/finding-172-saved-render-framing-underrepresents-the-edges|172]] measured the potential side cuts on saved metadata and checked five matched Gazebo seeds. On these courses vertical edge events dominated in both profiles. The pilot should test both axes before weighting the portrait stills toward side cuts.

- 2026-12-12: logged while answering whether 22 degrees should be the standard for simulation and training. Related: [[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]], [[projects/drone/problems/S15-the-simulated-camera-is-not-the-one|S15]], [[projects/drone/problems/C13-near-views-for-the-follow-goal|C13]].
- 2026-12-15: weighed at the owner's request ("add to the open data version as needed"): row 6 of [[projects/drone/plan/data-version-3-6|the version 3.6 proposal]], half the stills, all four edges. Waits for the owner's yes to the version.
- 2026-12-15: build plan written at the owner's request, from the code as it stood that day. Nothing built yet.
- 2026-12-15: version 3.6 approved by the owner, with this in it.
- 2026-12-17 ([[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]): the tall shape is not what loses on the real photos: version 3.6's pilot, tall half 54.4%, wide half 51.8%, both at half size. The tall stills stay in [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]].
- 2026-12-17, verdict for the versions it went into (triage of the candidates, the owner: "Triage and add check"): **Done.** Half the stills are rendered tall since version 3.6, kept in 3.6.2 and in [[projects/drone/plan/data-version-3-7|3.7]]. The tall half is not what loses on the real photos (version 3.6's pilot: tall 54.4%, wide 51.8%, [[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]). Its own mark (the video test sets turned upright) was not run. Nothing more to render.
