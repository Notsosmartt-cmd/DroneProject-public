---
title: >-
  Finding 146: The camera's tilt, read from the photos of 2026-12-11, is about 16 degrees down, not level
category: projects
tags: [drone, finding, audit]
node: finding
id: 146
number: 146
status: recorded
sources:
  - "conversation"
created: 2026-12-12T04:28:19Z
updated: 2026-12-12T04:28:19Z
summary: >-
  The camera's tilt, read from the photos of 2026-12-11, is about 16 degrees down, not level
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 146: The camera's tilt, read from the photos of 2026-12-11, is about 16 degrees down, not level

## What was found

Measured 2026-12-11, 23:30 to 23:50, from three photos taken with the Photo button (saved on the Pi, copied to `sources/downloads/camera_captures/`, git-ignored). The owner changed the camera's angle with no way to measure it, so the tilt was read from vertical edges in the pictures with `tools/pi_camera_view/estimate_tilt.py`. Vertical edges in the world (door frames, a can, a standing ruler) meet at one point in the picture; a level camera has it infinitely far away, and the lower it is in the picture the more the camera looks down. With the published lens (66.3 degrees across the sensor's long side, f = 980 px in the upright picture) that point gives the tilt and any roll about the lens axis. The method returned the true tilt within 0.1 degree on synthetic pictures of known tilt (0, 10, 16, 25, 35 degrees, with roll 0, 5 and -4).

| Photo | Edges used | Tilt down | 68% range | Roll left over |
|---|---|---|---|---|
| 23:14:30, the room (door frames, monitor, wall) | 13 edges, 2,300 px | **15.6 degrees** | 15.0 to 16.2 | -0.5 |
| the same, doors only | 13 edges | 15.1 | 14.6 to 15.7 | -0.4 |
| the same, shorter edges allowed | more edges | 16.3 | 15.9 to 16.9 | -0.6 |
| the same, lens 3 degrees wider or narrower than published | | 14.8 to 16.5 | | |
| 23:22:04, toy and green can, 0.3 m away | 5 edges at the left side | 17.3 (other settings 16.6) | 13.8 to 20.8 | -1.0 |
| 23:22:22, the same with a steel ruler standing in front | 5 edges at the left side | 24.8 (other settings 22.1) | 22.6 to 31.9 | -4.7 |

- **The room photo is the reliable one:** about **16 degrees down, give or take 4 to 5** (see the checks below), with almost no roll left over. The owner had described the camera as level before (not measured), so the change is about 16 degrees. The picture is sharp enough here for the edges to be clear.
- **Checks of 2026-12-12 on the room photo: the fit's own scatter (plus or minus 0.6) is much too small.** The left half of the picture (12 edges) gives 15.5 degrees and the right half (10 edges, the right door frame, furniture and the monitor's edge) gives 10.5, so edges that are not quite vertical or lens distortion move the answer by about 5. Undoing an assumed lens distortion first moves it: barrel k1 -0.06 gives 16.6, k1 -0.12 gives 20.4, pincushion +0.06 gives 14.3, +0.12 gives 14.4 (the real lens's distortion is not known). The best reading is therefore 16 degrees, likely between 11 and 20, probably nearer 14 to 18; barrel distortion, the usual kind in a small wide lens, would put it higher. Not checked: that the drone sat level, and that the angle was not changed after 23:14.
- **The toy-and-can photos are weak:** close up (about 0.3 m, the table's reflection fills half the picture), the lens soft at that distance, and the only long straight edges are the can and the ruler at the far left of the picture, where lens distortion bends lines (not corrected here). They agree with 16 degrees at the low end (17) and run higher with the ruler (22 to 25); reading the same edges by eye gave 34 to 36 degrees, which shows how little they pin down. Taken together the two close-ups allow anything from about 15 to 30 degrees. They give no reason to think the angle moved since 23:14, and none to rule it out.
- **The earlier toy photos (19:17, 20:25, at the old angle) are too soft** for the method (it found 0 to 2 usable edges, or nonsense), so the method could not be checked on the real camera at the old angle.
- **Limits:** the published field of view (66.3 plus or minus 3) is assumed; lens distortion is not corrected; edges must really be vertical (a leaning ruler adds error); the room photo is from 23:14 and the angle may have changed after it.

**The seven photos of the mount (pasted 23:24, `build-photos/2026-12-11_232444_camera-mount-after-tilt-01..07.jpg`) were looked at too and do not refine the number.** They were taken by hand from different directions, so the lens axis cannot be read against a known horizontal; the lens is half under pink tape; and the steel ruler held beside it leans 7 to 10 degrees in the pictures, so it is no vertical either. A rough reading of the lens barrel's ring planes against the ruler in photo 05 gave 15 to 25 degrees, which fits 16 but cannot sharpen it. What they do show: the board leans with its top forward, held by a lump of black putty or glue behind it and pink tape (the wedge of the diagram, done by hand), and the carbon plate reaches forward under the lens. Whether that plate shows at the bottom of the picture is not settled: the room photo's bottom edge shows a white desk edge, not black carbon, and the toy photos' bottom is smooth dark grey, which a very close, out-of-focus plate and the dark table would both give. Look at the bottom edge of the upright live view for a black carbon weave.

## Record

- Tool: `tools/pi_camera_view/estimate_tilt.py PHOTO_upright.jpg [--box x0,y0,x1,y1] [--out overlay.png]` (Hough lines on the photo's edges, a robust fit of the vertical vanishing point, bootstrap range). The synthetic check is described above (not saved as a test).
- Photos: `sources/downloads/camera_captures/20261211_231430_photo_upright.jpg`, `..._232204_photo_upright.jpg`, `..._232222_photo_upright.jpg` (made by `fetch_captures.sh`).

## Leads to

[[references/drone-camera-mount-as-built]] (Tilt) · [[projects/drone/problems/F6-the-cameras-lens-its-tilt-and-the|F6]] · [[projects/drone/problems/F13-the-level-camera-cuts-off-the-feet|F13]].
