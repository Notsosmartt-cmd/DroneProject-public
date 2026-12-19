---
title: >-
  Finding 244: A pose model finds the shoulders well enough and fits on the Pi
category: projects
tags: [drone, finding, audit]
node: finding
id: 244
number: 244
status: recorded
sources:
  - "conversation"
created: 2026-12-18T23:29:14Z
updated: 2026-12-18T23:29:14Z
summary: >-
  On rendered people a 6 MB pose model finds the shoulder width to 2.6% in half the pictures and 13% in 95%, and tells side-on; on the Pi one slow thread costs the shirt check 9 ms and no picture. Built in, off, not flown.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-18
---

# Finding 244: A pose model finds the shoulders well enough and fits on the Pi

## What was found

[[projects/drone/findings/finding-242-shoulders-give-the-distance-and-a|Finding 242]] needed shoulder points good to about 5% of the shoulder width. `yolo11n-pose.pt` (Ultralytics' release v8.4.0, 6.3 MB, downloaded with the owner's yes, checksum as published) gives about that on rendered people. **Distances are checked on rendered pictures only, proportions on real ones; no crouch, no wall and not the Gazebo figure yet. Nothing has flown.**

**How exact.** The wearer in the eight rendered follow clips (every third picture, 1,040 crops, 2% of them or less covered), shoulder width found against the true one, turned 30 degrees at most:

| What it looks at | From behind, 2.5 m (831): middle | half within | 95% within | From the front (73): middle | 95% within |
|---|---|---|---|---|---|
| **Upper 55% of the person, 160 px** | **0.99** | **2.6%** | **12.8%** | 1.07 | 8.3% |
| the same, 192 px | 0.99 | 2.7% | 12.3% | 1.09 | 10.9% |
| the same, 320 px | 0.98 | 2.7% | 15.3% | 1.10 | 12.4% |
| Whole person, 160 px | 0.93 | 3.5% | 24.5% | 0.96 | 12.5% |
| Whole person, 256 px | 0.94 | 2.8% | 13.0% | 1.00 | 9.5% |

"Within" is measured from the middle. The upper part at 160 px is as good as anything and the quickest.

**Facing or side-on.** 696 near people of version 3.7's stills, ten bodies in each scene, every heading, both shoulders found in 553. Shoulder to shoulder over shoulders to hips is about 0.7 to 0.75 facing or from behind and 0.12 to 0.15 side-on. Used from 0.65 up: 81% of the pictures within 30 degrees, 4% of those turned 45 degrees or more; of all that are used 14% read over 15% too far and 2% over 30%.

**What it costs on the Pi.** 43 ms a look on two threads, 63 on one, crop included, nothing else running. Beside the shirt check, on two clips at 15 pictures a second with the person detections given (on the drone the camera's chip makes them):

| Shoulder thread | turn_back_25: pictures worked | shirt check, middle (95%) | looks a second | back_hold_25: pictures | shirt check | looks |
|---|---|---|---|---|---|---|
| none | 388 | 39 ms (48) | 0 | 389 | 36 ms (43) | 0 |
| first build, two threads | 327 | 72 ms (124) | 8.0 | not counted | | |
| gives way, two threads | 379 | 49 ms (97) | 7.0 | 387 | 41 ms (82) | 4.3 |
| **gives way, one thread, every 0.13 s at most** | **388** | **48 ms (67)** | **7.3** | **388** | **39 ms (56)** | **3.9** |

The wearer was locked and seen in only 202 of back_hold_25's pictures, hence the fewer looks. In the node's own chain the width found was 0.98 to 0.99 of the true one, and none of 13 side-on readings passed.

**On real photos.** The wearer in the clips of 2026-12-12, uncovered and uncut, 150 px and taller: 336 crops, both shoulders found in 328. There is no true distance. Of the 244 in which they stand, shoulder width over their height in the picture:

| Wide over torso from | Used | Middle | 5 to 95% |
|---|---|---|---|
| 0.60 | 113 (46%) | 0.199 | 0.178 to 0.252 |
| **0.65 (set)** | **63 (26%)** | **0.204** | **0.182 to 0.256** |

The program takes 0.20. A sheet of 40 looked at by eye: no side view passes 0.65, nor do two front views whose shoulders were put far too close together (0.23 and 0.26), but about ten good front and back views at 0.58 to 0.65 are refused too. So on this wearer the shoulders will be used less often than on rendered people. 0.65 stays: these clips are a reference and nothing is tuned on them.

**Built in, off:** `shoulder_model` names the model, empty is off. A thread of its own; `shoulder_size` 160, `shoulder_threads` 1, `shoulder_period_s` 0.13, `shoulder_facing` 0.65. While shoulders are fresh (0.35 s) they give distance and height; for 5 s after, the whole box's height only as far as it fits; then as before. Node checks on the Pi: 1,157 and 787, 0 failed; no check covers the new joining code in `main.cpp`, the flights have to.

Next: two trial flights (`low12p`), then `low12` (8 of 8) and `line12` (11 of 12) on `shirt_node_first35`.

**Flown since:** the simulator's figure, crouches and walls, in [[projects/drone/findings/finding-245-recognised-by-place-the-wearer-lost|finding 245]].

## Record

- Real crops are padded with grey to a square: the first real table was made with the padding in the box and is thrown away. The copies on the Pi are deleted.
- Two more mistakes on the way: a first table of the stills read 17% too wide, because their distance is to the feet and was taken as to the chest; back_hold_25's first run had no detections (two runs on one port) and is left out.
- Model: `sources/downloads/yolo_pose/` and, for the node, `sources/downloads/yolo/ncnn/yolo11n_pose_160_ncnn_model`; on the Pi `~/pose_work`, the test build in `~/shoulder_work`. The drone's own program on the Pi is unchanged.

## Leads to

[[projects/drone/problems/F21-the-height-from-the-picture-locks-up|F21]], [[projects/drone/findings/finding-242-shoulders-give-the-distance-and-a|finding 242]]
