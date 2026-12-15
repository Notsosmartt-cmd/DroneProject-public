---
title: >-
  Finding 148: A card-and-string measurement puts the camera's tilt at about 22 degrees, higher than the picture-based 16
category: projects
tags: [drone, finding, audit]
node: finding
id: 148
number: 148
status: recorded
sources:
  - "conversation"
created: 2026-12-12T06:09:12Z
updated: 2026-12-12T06:09:12Z
summary: >-
  A card-and-string measurement puts the camera's tilt at about 22 degrees, higher than the picture-based 16
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 148: A card-and-string measurement puts the camera's tilt at about 22 degrees, higher than the picture-based 16

## What was found

Reported by the owner 2026-12-12: a standard playing card held flat against the front of the lens, rising from it, with a string and weight hanging from its top; the level distance from the string to the lens front was **about 33 mm** (method and diagram: `docs/qav250-reference/camera-tilt-photo-setup.png`, `docs/CAMERA_ANGLE_GUIDE.md`). A standard playing card is 88.9 mm (3.5 in) by 63.5 mm (2.5 in). **Confirmed by the owner (2026-12-12): the long side was vertical, its bottom at the lens front and the string tied at its top edge.**

- With the long side vertical (88.9 mm along the card): sin(tilt) = 33 / 88.9, so **tilt = 21.8 degrees**. A gap of 31 to 35 mm gives 20.4 to 23.2 degrees (the ruler reading's own error is about plus or minus 1.5 degrees).
- **This is higher than the picture-based 16 degrees** ([[projects/drone/findings/finding-146-the-cameras-tilt-read-from-the|finding 146]], likely 11 to 20). The two meet if the lens has barrel distortion: undoing a distortion of k1 = -0.11 to -0.14 before the picture method gives 20.4 to 21.7 degrees for all edges (left half 20 to 22, but the right half stays erratic, 4 to 14 degrees, so this is a consistency check, not a proof). Distortion of that size is ordinary in a small wide lens.
- **Best estimate now: about 22 degrees down, give or take 2**, from the card (a ruler reading that does not depend on the lens), with the picture method agreeing once barrel distortion is allowed.

Limits: the card must be flat on the lens front (it rests on the barrel's front rim, which is square to the lens axis within about a degree); the drone must have been level; one reading, not yet repeated or taken from the other side; where the gap was measured (level, at the lens front) is as in the diagram, not checked.

## Record

- The owner's measurement, reported in the chat of 2026-12-12; no photo. Arithmetic: `sin(tilt) = gap / card length`, equal to the diagram's `tan(tilt) = gap / drop` with the drop being the card's length times cos(tilt).
- The distortion cross-check: `tools/pi_camera_view/estimate_tilt.py` run on the 23:14:30 room photo after `cv2.undistort` with k1 from 0 to -0.16, all edges and left and right halves.

## Leads to

[[references/drone-camera-mount-as-built]] (Tilt) · [[projects/drone/problems/F6-the-cameras-lens-its-tilt-and-the|F6]] · [[projects/drone/problems/F13-the-level-camera-cuts-off-the-feet|F13]].
