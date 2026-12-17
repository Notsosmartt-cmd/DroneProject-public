---
title: >-
  D13: The measured camera look is not in training or in the video tests
category: projects
tags: [drone, problem, data]
node: problem
id: D13
area: data
status: done
track: software
found_in: the flight and footage review of 2026-12-15
sources:
  - "conversation"
created: 2026-12-15T17:06:10Z
updated: 2026-12-17T17:53:44Z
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
- 2026-12-17: the tests scored through the drone camera's look for the first time (`tools/audit/score_through_look.py`, version 3.2's stills, five runs): v3.1 test 89.0% -> 83.9%, v3.2 test 83.7% -> 71.4%, v3.3 pilot test 77.1% -> 64.8%, the real photos 61.2% -> 60.7%. The look costs 5 to 12 points on renders. T8 of [[projects/drone/plan/training-tests|the training tests]] trains through it.
- 2026-12-17, 11:18: tested (training test T8, [[projects/drone/findings/finding-232-brighter-shirt-in-training-lifts-the|finding 232]]): half the training pictures through the camera look gain 2 to 8 points on rendered tests seen through the look, and lose 5.3 on the phone photos as they are (−1.2 through the look). Meets its mark; taken into step 6 on base36 beside a model without it. Whether it stays needs a call on which real pictures stand for the drone's camera.
- 2026-12-17, 12:55, closed (the owner: "finish whatever is open for the shirt recognizer"): **done.** The camera look is measured into scoring: every still test and the real photos can be scored through it (`tools/audit/score_through_look.py`). In training it gains 2 to 8 points through the look on version 3.2's stills alone ([[projects/drone/findings/finding-232-brighter-shirt-in-training-lifts-the|finding 232]]) and nothing on the full set with version 3.6.2's stills ([[projects/drone/findings/finding-233-on-the-full-training-set-the|finding 233]]): not taken up.
