---
title: >-
  Finding 200: In the real crops the shirt's blue is a third brighter than in the renders and varies more across the cloth
category: projects
tags: [drone, finding, audit]
node: finding
id: 200
number: 200
status: recorded
sources:
  - "data/real-footage-review-2026-12-15/cloth_look.csv"
created: 2026-12-15T15:52:59Z
updated: 2026-12-15T15:52:59Z
summary: >-
  In the real crops the shirt's blue is a third brighter than in the renders and varies more across the cloth
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 200: In the real crops the shirt's blue is a third brighter than in the renders and varies more across the cloth

*Measured 2026-12-15, 12:40 EST, from the 69 real crops labelled target ([[projects/drone/findings/finding-166-the-shirt-model-agreed-with-132|finding 166]]) and target crops of two rendered training sets. No training; no real crop was copied into a pool.*

## What was found

The pixels that are blue cloth were picked out in every crop and their colour measured. Middle value, with the middle half of the crops in brackets:

| | Real, labelled target | Rendered, version 3.2 a | Rendered, version 3.5 pilot |
|---|---|---|---|
| Crops measured | 68 | 329 | 83 |
| Hue of the cloth | 222 degrees (222-226) | 218 (214-220) | 218 (216-223) |
| Saturation | 57% (52-75) | 60% (44-73) | 53% (40-72) |
| Brightness | 43% (32-49) | 28% (23-36) | 27% (22-34) |
| Light to dark inside the cloth | 27% (17-34) | 17% (11-25) | 19% (8-25) |
| Long side of the crop | 563 px (284-969) | 135 px (91-210) | 153 px (101-289) |

- The colour itself agrees: hue within 4 degrees, saturation the same.
- The rendered cloth is about a third darker (27-28% against 43%).
- It is also flatter: less difference between the lit and the shaded parts of the shirt (17-19% against 27%). The renders' cloth does not form folds of its own ([[references/drone-real-footage-blender-review|the Blender comparison page]]).
- The real crops are about four times as large as the rendered ones, so their sharpness cannot be compared from these sets.

## What this does not show

- What the drone's own camera gives. The real crops are from a phone, which sets its own exposure; the AI Camera has darker shadows than a render ([[projects/drone/findings/finding-156-the-real-cameras-look-measured-and|finding 156]]).
- More than one day and one wearer: 68 crops from six clips of 2026-12-12.
- That this is why the classifier agreed with only 132 of the 202 reviewed crops. It is a measured difference, not a tested cause.

## Record

`data/real-footage-review-2026-12-15/cloth_look.py`, per-crop values in `cloth_look.csv` beside it. Blue cloth: hue 190 to 260 degrees, saturation over 27%, brightness over 14%, at 192 px on the long side; crops with fewer than 150 such pixels are left out (1 real crop). Up to 400 rendered crops a set, drawn with a fixed seed.

## Leads to

[[projects/drone/problems/C14-more-variation-in-the-shade-of-blue|C14]] and [[projects/drone/problems/D4-the-classifier-may-be-reading-the-exact|D4]]: brightness and shading, not hue, are where the renders differ. A paired test for it fits rows 4 and 5 of [[projects/drone/plan/synthetic-quality-execution|the synthetic data improvement plan]]; the same script measures any new batch.
