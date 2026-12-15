---
title: >-
  D11: The camera's own detector sees people sideways
category: projects
tags: [drone, problem, data]
node: problem
id: D11
area: data
status: in-progress
track: software
sources:
  - "conversation"
created: 2026-12-12T00:46:39Z
updated: 2026-12-12T16:22:30Z
summary: >-
  The camera's own detector sees people sideways
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# D11: The camera's own detector sees people sideways

**Status:** in-progress (2026-12-12: the standard is option 4, [[projects/drone/plan/turned-detector|the plan]]) · **Area:** data and models · **Who:** software. **The owner cannot move the camera (2026-12-11), so the roll stays**; option 1 below is out; option 4 is the standard ([[references/drone-camera-mount-as-built]]).

## Problem and evidence

The AI Camera runs its detector on the sensor's picture, before anything reaches the Pi, and the sensor can only flip 180 degrees. With the camera rolled 90 degrees left every person is seen lying on their side. Measured ([[projects/drone/findings/finding-135-a-person-seen-sideways-is-found|finding 135]]), on the close-follow test set at 2.5 to 6 m, float models, found in any frame: the stock YOLO11n 100% upright, **58% sideways**; the version 3.2 fine-tuned detector 69% upright (its known gap at close range), **0% sideways**. At 8 to 15 m the stock model falls from 94-100% to 60% at 8-10 m and 7% at 12-15 m. Both models were trained and chosen on upright people.

## Fix

Options, in order of cost (none is started):
1. ~~Remount the camera upright~~: **out, the owner cannot move it (2026-12-11).**
2. **Detect on the Pi instead (the likely first step):** shrink the picture to the detector's size and turn that 90 degrees anticlockwise (0.12 ms, [[projects/drone/findings/finding-136-turning-the-whole-camera-picture-costs|finding 136]]); the Pi's own detector then sees the upright picture and the upright figures hold. Costs the Pi's cores the camera would have saved (2.9 of 4 in the earlier pipeline measurement, 9.65 frames a second); needs [[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]].
3. **Train the camera's model on sideways people:** a training recipe (`sim/shirt_render/recipes/`, built by `pools.py`) that turns the existing pools' images and labels 90 degrees clockwise, then re-export (`tools/imx500/export_imx.py`) and package. A change to the training recipes: it waits for the owner's yes and goes in as a candidate page (C), not a new data version of its own (`docs/DATA_POOLS.md`).

4. **Turn the detector instead of the picture (2026-12-12, the way to go):** the stock model with its filters turned 90 degrees, no training ([[projects/drone/findings/finding-155-turning-the-detectors-filters-gives-a|finding 155]]): as good sideways as upright in full precision. The 8-bit conversion is being made. Option 3 is then not needed.

## Test and pass mark

Score the model that will fly on both video test sets with `--rot cw` (`tools/imx500/score_imx_video.py`), the 8-bit export with `--modes imx --rot cw`, as it would sit on the camera: sideways recall within 5 points of the same model upright, and at least 90% at 0-6 m on set 2 and at 8-12 m on set 1. Then the real camera, once the owner stands in front of it at 2 to 3 m after the focus is set.

## History

- 2026-12-11: found while the owner's camera photos showed the roll; measured the same day (finding 135). Logged from the state of round R030.
- 2026-12-11: the mount's effects and the order of the changes are on [[projects/drone/plan/camera-mount-changes|what the mount changes]].
- 2026-12-12 01:45 ([[projects/drone/findings/finding-149-with-everything-running-the-pi-sees|finding 149]]): on the Pi with the camera running, the detector and classifiers give 3.4 pictures a second, 1.4-2.3 with the ground speed beside them. Option 2 as it is may be too slow; being measured overnight.
- 2026-12-12 10:40 ([[projects/drone/findings/finding-153-the-camera-chip-gives-14-results|finding 153]], [[projects/drone/findings/finding-154-at-4-bits-the-person-detector|finding 154]]): the camera's own detector gives 14 results a second, not 6.5, once the camera runs at 14 frames a second, with the Pi 10-29% busy. That makes option 3 (retrain for the sideways view, 8 bits) the better one; it waits for the owner's yes. Follows at that speed: round `chip14` (upright pictures, so as if retrained).
- 2026-12-12 12:00 ([[projects/drone/findings/finding-158-the-8-bit-turned-detector-finds|finding 158]]): 8 bits, sideways: 99.7% found, the same as the stock model upright. Left: the score through the camera's look and on the real footage, then the Pi's settings.
- 2026-12-12 12:40 ([[projects/drone/findings/finding-159-the-8-bit-turned-detector-passes|finding 159]]): through the camera's look, 8 bits: 98.4% on the real footage, 100% on the clips. Left: the rolled follow, then the Pi's settings.
