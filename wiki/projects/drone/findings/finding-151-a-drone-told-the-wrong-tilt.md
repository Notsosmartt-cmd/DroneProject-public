---
title: >-
  Finding 151: A drone told the wrong tilt does not start or rushes at the wearer
category: projects
tags: [drone, finding, audit]
node: finding
id: 151
number: 151
status: recorded
sources:
  - "conversation"
created: 2026-12-12T10:53:38Z
updated: 2026-12-12T10:53:38Z
summary: >-
  A drone told the wrong tilt does not start or rushes at the wearer
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 151: A drone told the wrong tilt does not start or rushes at the wearer

*2026-12-12 02:40-05:45, rounds `tilt22_told18` to `_told26`: the camera 22 degrees down, the node told another angle; 2.0 m up, 2.5 m behind, 2 flights each with GPS on and off. Problems F6, F13, F2.*

## What was found

| Told | Flights that followed | Nearest | 
|---|---|---|
| 18 or 20 (camera lower than told) | **0 of 8** | never started |
| 22 (right) | 4 of 4 | 1.10 m |
| 24 | 4 of 4 | **0.49 m** |
| 26 | 3 of 4 | **0.20 m** |

- **Near by, two degrees is small; far off it is not.** Told 20, a wearer at 2.5 m reads 2.7 m, but one at 9 m reads 10.8 m. The node starts a follow only inside 10 m and in this course the wearer comes no nearer than 8.8 m on their own, so it never started.
- **Told 24 or 26, the drone rushes in.** (Corrected 2026-12-12 08:00. This page first said the wearer was walking towards the drone and the brake did not allow for it. That was wrong: the starts are the same as in the flights that kept their distance.) Told 26, a wearer 9.1 m away reads 7.4 m; the error shrinks as the drone flies in (5.9 m read at 5.1 m, the turn of the nose and the delay in it too), so the wearer seems to walk away at up to 1.8 m/s, and the drone, told to match their speed, is still asked for 1.9 m/s when they are 2.6 m away. With the right tilt it is asked for 0.8-1.0 m/s there and stays over 1.5 m on the way in.
- **So the angle wants to be known to about one degree,** and the owner's reading is give or take 2 ([[projects/drone/findings/finding-148-a-card-and-string-measurement-puts|finding 148]]). Too small an angle in the settings is the safe side (it does not start); too large is the dangerous one.

## What was tried

`follow_brake_closing` (a person's speed towards the drone taken off the forward limit) was built for the wrong explanation. Flown at the right tilt: the same as without it (started from up to 13 m: 4 of 4 and 4 of 4 flights, nearest 1.12 and 1.11 m; normal follows 6 of 6, nearest 1.11 m). It does no harm and no good was shown; it stays off.

## Record

- `sim/flights/places/tilt22_told*/`, `walkup_old_brake/`, `walkup_new_brake/`, `normal_new_brake/`.

## Leads to

[[projects/drone/problems/F2-nothing-protects-the-gap-when-the-person|F2]], [[projects/drone/problems/F6-the-cameras-lens-its-tilt-and-the|F6]], [[projects/drone/problems/F13-the-level-camera-cuts-off-the-feet|F13]].
