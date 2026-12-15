---
title: >-
  Finding 203: The real footage shows the renders a third flatter than real pictures and the Gazebo shirt half as bright
category: projects
tags: [drone, finding, audit]
node: finding
id: 203
number: 203
status: recorded
sources:
  - "data/real-footage-review-2026-12-15/real_vs_render.txt"
created: 2026-12-15T17:29:30Z
updated: 2026-12-15T17:29:30Z
summary: >-
  The real footage shows the renders a third flatter than real pictures and the Gazebo shirt half as bright
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 203: The real footage shows the renders a third flatter than real pictures and the Gazebo shirt half as bright

*Measured 2026-12-15, 17:20-17:55 EST, from the real footage of 2026-12-12 (4,695 people found in 1,215 frames), the rendered stills of versions 3.2 and 3.5 and 28 pictures of the Gazebo figure. No render and no training; no real crop was copied into a pool.*

## What was found

Middle value, with the middle half in brackets.

| | Real footage | Rendered, version 3.2 a | Rendered, version 3.5 pilot |
|---|---|---|---|
| The wearer's size (side of the cut-out) | 497 px (276-963); 59% over 400 px | 127 px; 3% over 400 px | 290 px; 37% over 400 px |
| Contrast of a person's cut-out, same size band | 16% (12-19) | 11% (7-15) | 10% (7-14) |
| Sharpness, same size band | 266 (77-1,507) | 230 (97-525) | 214 (102-431) |
| Boxes wider than 0.6 of their height (bent, sitting, cut or half hidden) | 21%; 40% at the playground | 21% | 31% |
| Boxes touching the picture's edge | 7% (3 to 13% by clip) | 0% | 10% |
| People in a picture, outdoors | 1 (1-2) | 3 (2-5) | 3 (2-5) |
| Other people's tops: dark / another colour / grey or white / blue | 47 / 33 / 13 / 6% (the mall) | 24 / 19 / 25 / 32% | 28 / 18 / 25 / 29% |

- **Size.** At the follow distance a 1.75 m person is about 535 px tall in the mounted camera's picture, the size of the real crops. Version 3.5's near band moved the renders there; version 3.2 has almost none that large.
- **Contrast.** The renders are about a third flatter than the phone's pictures. The stills use Blender's AgX view with no look and aim at a mean brightness of 0.40 (`sim/shirt_render/env_render.py`). The drone's own camera has more contrast than a render, not less ([[projects/drone/findings/finding-156-the-real-cameras-look-measured-and|finding 156]]).
- **Sharpness** agrees in the middle; the real pictures spread wider both ways.
- **Pose and cut.** Version 3.5's share of bent and cut people is close to the real one. Version 3.2 has no cut people at all.
- **Clothes.** More blue tops among the rendered others is by design (the hard cases). Dark tops are half as common as in the real pictures.

**The shirt's cloth in three places**

| | Hue | Saturation | Brightness | Light to dark inside the cloth |
|---|---|---|---|---|
| Real, labelled target (68 crops) | 222 degrees | 57% | 43% | 27% |
| Blender, version 3.5 pilot (83) | 218 degrees | 53% | 27% | 19% |
| The Gazebo figure (28 pictures, one world) | 224 degrees | 90% | 22% | 13% |

- The Gazebo figure's shirt is half as bright as the real one, far more saturated and half as shaded. The hue is right in all three.

## What this does not show

- The drone's own camera: the real pictures are a phone's, on one day.
- The Gazebo figure in other worlds or lights: 28 pictures from one world.
- What any of these differences costs a model: nothing was trained or scored.

## Record

`data/real-footage-review-2026-12-15/real_vs_render.py`, output `real_vs_render.txt`; the cloth is measured as in [[projects/drone/findings/finding-200-in-the-real-crops-the-shirts|finding 200]]. Size band for contrast and sharpness: cut-outs 150 to 320 px on a side, shrunk to 160 px. The Gazebo pictures are `sources/downloads/gazebo_figure_hue_review/proposals` (from `sim/environments/figure_view/scene_grass_trees_figures_mpfb_1fps_fixed`).

## Leads to

[[projects/drone/problems/C25-the-rendered-shirt-is-a-third-darker|C25]] and row 7 of [[projects/drone/plan/data-version-3-6|the version 3.6 proposal]]: the picture's contrast goes with the cloth. [[projects/drone/problems/S30-the-gazebo-figures-shirt-is-half-as|S30]]: the Gazebo figure's shirt. [[projects/drone/problems/D14-the-scoreboard-has-no-real-crops-labelled|D14]]: what is labelled. Row 1 of the proposal: the near band is where the real sizes are.
