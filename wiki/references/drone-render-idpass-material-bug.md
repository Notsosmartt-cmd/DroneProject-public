---
title: >-
  Identification-pass material fault: the heart print on rendered backs (found and fixed 2026-12-04)
category: references
tags: [drone, synthetic-data, bug, blender, data-quality]
sources:
  - "local: sim/shirt_render/env_common.py (id_pass), sim/shirt_render/check_id_pass.py"
  - "local: sim/shirt_render/data_pools.json (v3 withdrawn_batches)"
created: 2026-12-04T00:00:00Z
updated: 2026-12-04T00:00:00Z
summary: >-
  The label render emptied and refilled each person's material list, which reset every face of the shirt to the front panel: from a person's first label render on, the heart print covered backs and sleeves, trousers rendered wrong, and back views were labelled as showing print. Version 3 was rendered with it and is deprecated; fixed and guarded by a regression check.
provenance:
  extracted: 0.85
  inferred: 0.1
  ambiguous: 0.05
base_confidence: 0.85
lifecycle: draft
lifecycle_changed: 2026-12-04
---

# Identification-pass material fault (found and fixed 2026-12-04)

> Hub: [[projects/drone/drone-project-overview]]. Data versions: [[references/drone-data-versions]]. Quality method: [[references/drone-training-data-quality]].

## What went wrong
Every version 3 still had a second render, the identification pass (`env_common.id_pass`), that swaps each person's materials for flat colour codes to measure who is where, which part of the top is print-bearing and where the print is. It swapped them with `mesh.materials.clear()` followed by `append()`, and put the originals back the same way. Clearing a mesh's material list resets every face's material slot to 0. The printed top has four slots (front panel, back panel, left sleeve, right sleeve); after the clear, all of its faces used slot 0, the front panel.

Effects, from the first identification pass of each person in a Blender process onward:
- **Images:** the front texture, heart print included, covered the whole top: the back showed the heart (mapped through the back panel's coordinates) and the sleeves showed pieces of the front texture instead of the lettering. Trousers and other multi-slot clothing also collapsed to one slot, so legs rendered with the wrong material (often looking bare).
- **Labels:** the identification pass itself ran after the clear, so it treated the whole top as the front panel and counted the heart as visible print on back views. Back views were labelled "target, print in view" from a print that the real shirt does not have on its back.
- **Look-alikes** in the same cloth without print looked almost unchanged (one plain texture everywhere), so the fault was visible only on the target.

A person's first still in a process rendered correctly; batch `a` rendered most scenes in long single processes (Pine Ridge's 400 stills in one), so nearly every target crop after the first few is affected.

## How it was found
- The first classifier trained on version 3 batch `a` accepted 81.5% of rendered back views on the solo grid but only 20.3% of real back views, the same as the version 1 model, although the real back crops visibly show the sleeve lettering.
- Weather test renders of the same scene in every weather showed the target from behind with the heart on their back. A contact sheet of batch `a` target crops by heading showed the heart on 7 of 8 back views (back of the head, backs of the legs and heels in view); the textures themselves were correct (front heart, plain back).
- The front/back slot assignment, the motion-capture poses (all within 16 degrees of the assumed facing) and the heading arithmetic all checked out. One person rendered alone from behind showed a plain back; the same person rendered again after one identification pass showed the heart. The shirt's face slots went from four slots (3,376 / 3,420 / 2,364 / 2,364 faces) to one (11,524 faces on slot 0).

## Fix and guard
- `id_pass` now replaces materials slot by slot (`mesh.materials[k] = m`) and restores them the same way, so face slots never change.
- Verified: slots identical before and after the pass; the render after the pass matches the one before (mean difference under 0.01 of 255); from behind, the pass finds print only on the sleeves (731 print-bearing pixels, 40 print pixels for a person at 5 m in a 480 x 640 test), and a batch-`a` back view re-rendered with the fix dropped from 280 to 33 counted print pixels.
- `sim/shirt_render/check_id_pass.py` (run in Blender) fails if the pass changes any face slot or the render; run it after any change to `people.py` or `env_common.py`.
- Two other `materials.clear()` uses in `people.py` (single-material parts at build time) are harmless. `person_mask` (used by `env_test.py`) only hides objects.

## What it affected
| Set | Affected | Action |
|---|---|---|
| Version 3 batch `calib` (80 stills) | yes | withdrawn; its label-rule thresholds and the "back views always show print" finding came from the fault |
| Version 3 batch `a` (1,460 stills, cut and audited) | yes | withdrawn; version 3 deprecated |
| First version 3 classifier (`runs/cls_v3_a_2class`) | trained on batch `a` | results kept as measured, not used for conclusions about version 3's design |
| Weather test renders before the fix | yes | test only, re-rendered after the fix |
| Versions 1 and 2, solo grid, window copy, `env_test.py` scenes, real crops | no (never ran the pass) | none |

Retracted because they came from the fault: rendered back views "always show print" (calibration), "can't tell is rare because the lettering shows from behind", the version 3 back-view share of print, and the reading that the version 3 model's real back-view failures were a render-to-real gap in camera or pose alone. Real back crops do show the sleeve lettering, but small; how often a rendered back shows enough print is to be measured again from fixed renders (version 3.1 calibration).

## Lessons
- Check label masks against the rendered image by eye on a sample of each view (front, side, back) before cutting a batch; a contact sheet by heading would have shown this in the calibration batch.
- A render that changes scene state and restores it needs a before/after test; `check_id_pass.py` is that test.
