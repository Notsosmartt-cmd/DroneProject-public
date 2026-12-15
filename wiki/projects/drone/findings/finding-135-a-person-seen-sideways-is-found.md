---
title: >-
  Finding 135: A person seen sideways is found far less often: the stock YOLO11n drops from 100% to 58% at 2.5 to 6 m
category: projects
tags: [drone, finding, audit]
node: finding
id: 135
number: 135
status: recorded
sources:
  - "conversation"
created: 2026-12-12T00:54:40Z
updated: 2026-12-12T00:54:40Z
summary: >-
  A person seen sideways is found far less often: the stock YOLO11n drops from 100% to 58% at 2.5 to 6 m
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 135: A person seen sideways is found far less often: the stock YOLO11n drops from 100% to 58% at 2.5 to 6 m

## What was found

Measured 2026-12-11, 19:36 to 19:54, on this PC (CPU only), for the owner's mount: the AI Camera rolled 90 degrees to the left ([[references/drone-camera-mount-as-built]]), so the camera's own detector sees every person lying on their side. The two simulated video test sets were fed to the float detectors upright and turned 90 degrees clockwise (the world's up at the picture's right, as on the mount), the truth boxes turned with them. "Found" is the usual test: any person box (score 0.1 or more) matches the wearer's visible box at IoU 0.3, every fifth frame, detection only (no tracker). Test set 2 is the close follow (target 2.5 to 4 m, 8 clips, 546 frames in the 0-6 m row); set 1 is 8 to 15 m.

| Detector and input | Set 2, 0-6 m upright | Set 2, 0-6 m sideways |
|---|---|---|
| Stock YOLO11n, squeezed to 640 (the camera's geometry, float) | 100% | **58%** |
| Stock YOLO11n, letterboxed to 320 (the Pi's own path, float) | 100% | 46% |
| Version 3.2 fine-tuned, squeezed to 640 | 69% | **0%** |
| Version 3.2 fine-tuned, letterboxed to 320 | 97% | 50% |

| Set 1 (8 to 15 m), found | 8-10 m upright / sideways | 10-12 m | 12-15 m |
|---|---|---|---|
| Stock YOLO11n, squeezed 640 | 94% / 60% | 98% / 29% | 100% / 7% |
| Stock YOLO11n, letterboxed 320 | 92% / 20% | 95% / 7% | 95% / 12% |
| Fine-tuned 3.2, squeezed 640 | 99% / 37% | 100% / 36% | 98% / 49% |
| Fine-tuned 3.2, letterboxed 320 | 99% / 67% | 99% / 58% | 100% / 61% |

- **Clip by clip (stock, squeezed 640, set 2, sideways, hits out of 78):** back_hold 29, cross_close 74, cross_print 28, group 32, stop_go 73, trees_snow 19, turn_back 64, walk_away_9 4 of 76. Upright every clip is 78 of 78 (walk_away_9 76 of 76). It is worst for a person seen from behind and far, best when the person crosses the picture.
- **The farther the person, the worse:** 58% at 2.5 to 6 m, 25% at 6 to 8 m, 0% at 8 to 10 m (set 2, stock, squeezed). A turned-back picture (the Pi turns the frame 90 degrees anticlockwise; what that costs is in [[projects/drone/findings/finding-136-turning-the-whole-camera-picture-costs|finding 136]]) is the upright picture again, so the upright figures hold for the Pi's own detector.
- **The camera's own detector cannot be given a turned picture:** it runs on the sensor's picture before the Pi sees anything, and the sensor can only flip 180 degrees.
- **Limits:** float models, not the camera's 8-bit exports (those lost 1 to 4 points upright, in the table "Scores on video test set 1" of `docs/SIM_SETUP.md`); the exports were not run sideways (2.2 s a frame). Simulated people were rendered upright and turned afterwards; the real mount also turns a little left, and the real picture is dim and out of focus. Detection only: the node needs a person in several frames in a row to track.

## Record

- Script: `tools/imx500/score_imx_video.py`, given two new options on 2026-12-11 (`--rot none|cw|ccw` turns the camera's 4:3 view and the truth boxes; `--vset` picks the test set; defaults unchanged, so earlier results reproduce). Run in WSL, one job at a time, `CUDA_VISIBLE_DEVICES=""`, `--modes sq640,lb320 --stride 5`; weights `sources/downloads/yolo/yolo11n.pt` and `sim/shirt_render/runs/det_v3.2_a/det_416_1cls_s1/weights/best.pt`.
- Outputs in `tools/audit/results/2026-12-11/`: `rot_<model>_<none|cw>.json` and `.log` (set 1), `rot2_<model>_<none|cw>.json` and `.log` (set 2).
- A first timing of the turn with `ffmpeg -vf transpose=2` (6.06 s against 5.25 s for decoding alone on the 282-frame clip, about 2.9 ms a frame) was replaced the same day by the benchmark in [[projects/drone/findings/finding-136-turning-the-whole-camera-picture-costs|finding 136]], which measures the methods the node could use (2.2 to 11 ms for the whole picture, 0.002 to 0.3 ms for boxes and crops).

## Leads to

[[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]] (the camera's own detector) · [[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]] (the node's roll setting) · [[projects/drone/problems/H5-the-camera-is-not-here-and-its|H5]] (the mount, the owner's choice).
