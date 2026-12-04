---
title: >-
  3D modelling methods from short videos, and what applies to the shirt renders
category: references
tags: [drone, blender, synthetic-data, modelling-method]
sources:
  - "local: sources/downloads/video_tips_2026-12-03/ (five transcripts, two screenshots)"
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T18:00:00Z
summary: >-
  Five short videos on building 3D models with a coding agent and Blender (silhouette overlap loop, written build spec, shape before textures, a character add-on), judged against the shirt and people renders. The silhouette loop and the shape-first order apply; generated reference images and the add-on do not.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-03
---

# 3D modelling methods from short videos, and what applies to the shirt renders

> Saved 2026-12-03 from the owner's screen recordings of short social videos (four from the channel Oddblock Studios, one about a Blender add-on). The owner's speech-to-text transcripts and two screenshots of the prompts are kept locally in `sources/downloads/video_tips_2026-12-03/` (git-ignored); this page summarises them in its own words. Claims in the videos (accuracy figures, build times) are the creators' and were not checked. Hub: [[projects/drone/drone-project-overview]]. Shirt work: [[references/drone-synthetic-shirt-data]].

## What the videos say
| Recording | Method | Steps, in short |
|---|---|---|
| 17-29-35, screenshot `silhouette_method_prompt.webp` | **Silhouette method** | Give the agent reference images. After each build, render the model's silhouette from the reference's angle, overlay the two outlines, score the overlap (IoU), zoom in where they disagree, fix those parts, repeat until the score stops improving, and report the score each round. The creator says a game prop reached about 94% overlap in about 20 minutes. |
| 17-31-12 and 17-32-32, screenshot `design_spec_prompt.webp` | **Design spec method** | Make a hero image, a turnaround and an exploded diagram; have a vision model write a markdown build spec (overview; proportions as ratios and each part as a % of length; parts list with shape, size, attachment and exact counts; a hex code for every colour; glowing parts; moving parts; where images disagree, trust the hero image); then build from the spec, not the images. |
| 17-33-57 | **Clay model first** | Make the reference image, build an untextured clay model, have reviewer agents compare its silhouette with the reference and correct shape and proportions; only then do textures, materials and lighting. |
| 17-33-11 | **Avatar Creator add-on** | A Blender add-on for realistic characters: over 150 body and face shape controls, over 110 expressions, hair, outfits, tattoos, and wrapping clean topology onto a scan or sculpt. Price and licence not stated in the video; not checked. |

## Does it apply here?
**Yes, in part.** The shirt renders so far were tuned in the opposite order to the clay-first advice: textures and colour first, shape left generic. A render of the 3D shirt alone (2026-12-03, `sim/shirt_render/out/shirt_alone.png`) and a rough mesh measurement show shape errors the silhouette method is built to catch:

| Shirt size | Measured on the real shirt (floor tiles, US Letter scale) | 3D shirt now (mesh estimate) |
|---|---|---|
| Chest, laid flat | 54.5-55.7 cm | about 57 cm (half the girth at chest height) |
| Lower body, laid flat | 52.4 cm (IMG_2423) | about 65 cm at hip height: the hem flares out too far |
| Length, collar to hem | 70.2 cm | about 66 cm |
| Sleeve | 51-54 cm from the shoulder seam | about 46 cm shoulder joint to wrist; the cuff stops short of the wrist |

The render also shows texture smear along both side seams and a faint line at the bottom of the back.

| Idea | Use here | Why |
|---|---|---|
| Silhouette overlap loop (IoU) | **Use** | Real outlines exist: the straightened flat-lay photos give the shirt's true outline at known scale, and the clear-glass window video shows the worn outline. A scripted loop can score the 3D shirt against them and adjust hem flare, length and sleeve length. This is a geometric check alongside the classifier score, which says only "accepted or not". |
| Shape before textures and light | **Use, as an order** | Fix the shirt's cut (and trouser width) before more colour, blur and lighting tuning, so later tuning is not compensating for a wrong shape. |
| Written build spec with numbers | **Use, lightly** | The measurements already exist. Writing them as one spec (sizes as % of length, print position and size, hex colours from the photo-derived cloth colour, rib bands, what moves) gives the loop its targets and makes changes checkable. |
| Generated hero, turnaround and exploded images | **Do not use** | Real photos of the actual shirt are better references than generated pictures, which can invent print detail. |
| A second vision model to write the spec | **Not needed** | The numbers come from measurement of the photos, not from reading images by eye. |
| Avatar Creator add-on | **Not now** | MPFB (free, installed) already covers bodies, hair, clothes and rigging; at 100-400 px tall, face detail and expressions do not matter. Revisit only if MPFB bodies prove to be a limit and the add-on is free. |
| Long hair on the model | **Dropped (owner's call, 2026-12-03)** | The rendered target no longer wears long hair. |

## Applied to the shirt (2026-12-03)
- **Spec:** `docs/SHIRT_BUILD_SPEC.md` (proportions, parts and counts, hex colours, moving parts, where sources disagree).
- **Outline loop:** `sim/shirt_render/shirt_profile.py` measures the 3D shirt as if laid flat (half the girth every centimetre down the body; half the sleeve girth every centimetre along the arm); `sim/shirt_render/shirt_outline.py` takes the real outline from the three straightened flat-lay photos, draws both as flat outlines, scores the overlap (IoU) and writes red/blue overlay images. Three rounds of settings (29, 30 and 9 cuts), stopping when the score stopped improving.
- The two scores before and after (body from the armpits to the hem; sleeves): 0.909 to 0.919 and 0.744 to 0.877. The body briefly reached 0.939, but only by pulling the hem in under the hips, which made the shirt balloon when rendered; the hem now hangs straight or flares and never tucks in. Seen by eye, not by the score: the outline score measured widths only, so the render had to be checked as well.
- What changed: wider, boxier chest starting higher (the real shirt is 60 cm flat at the armpits, the model was 51 cm); narrower hem target; sleeves longer (ending a little past the wrist, as on an oversized shirt) and tapering from near the shoulder (real 24 cm wide near the seam to 12 cm at the cuff).
- Left over: the model body's hips are wider than the real shirt's lower half, so the lower body is still 3-6 cm too wide flat. A slimmer build for the target or a worn-outline check against the video is next.

## Worn-outline check (not done yet)
Compare the shirt's outline in the clear-glass video (arms-out frames, blue-cloth mask) with the window twin rendered from the same camera; needs a person segmentation model or the colour mask, and pose matching.
