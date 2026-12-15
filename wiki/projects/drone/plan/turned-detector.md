---
title: >-
  The turned detector on the camera's chip (the standard)
category: projects
tags: [drone, plan, detector, imx500, camera]
id: turned-detector
sources:
  - "conversation (the owner, 2026-12-12: log this and let it be standard)"
  - "local: tools/imx500/turn_model.py, tools/imx500/score_turned.py"
created: 2026-12-12T16:25:00Z
updated: 2026-12-12T16:25:00Z
summary: >-
  The owner's standard since 2026-12-12: the person detector runs on the camera's chip, trained upright and turned 90 degrees to match the sideways mount; the picture is not turned for it. The steps left, and how to do it again for a new detector.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# The turned detector on the camera's chip (the standard)

**The standard (the owner, 2026-12-12): turn the detector, not the picture.** The camera is mounted on its side and its chip can only be shown what the lens sees. A detector is made of small pattern filters; with every one of them turned 90 degrees it sees sideways people as it saw upright ones ([[projects/drone/findings/finding-155-turning-the-detectors-filters-gives-a|finding 155]]). So:

- **Pictures are rendered, stored, labelled and trained on upright**, as before. Nothing is rendered or trained sideways.
- **The last step before the camera turns the finished detector** (`tools/imx500/turn_model.py`). No training, seconds of work, the same for every later detector.
- **The detector runs on the camera's chip** at 14 camera frames a second ([[projects/drone/findings/finding-153-the-camera-chip-gives-14-results|finding 153]]), 8 bits ([[projects/drone/findings/finding-154-at-4-bits-the-person-detector|finding 154]]).
- **The Pi turns only what it looks at itself:** the boxes it gets from the chip, and the small cut-outs for the shirt checks ([[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]]).
- The fallback stays: the stock detector on the Pi's processor, with the shrunken picture turned for it.

## What was shown

Stock YOLO11n, 624 close-follow pictures, full precision: 99.8% of the wearer found upright, 75.8% sideways, **99.8% sideways with the turned detector**; false boxes 5.9 per 100 both ways.

## The plan

| # | Step | Passes when | State |
|---|---|---|---|
| 1 | Turn the stock detector | as good sideways as upright | done, [[projects/drone/findings/finding-155-turning-the-detectors-filters-gives-a|finding 155]] |
| 2 | Make it 8 bits for the chip | it converts and fits in 8 MB | done: 7.17 of 8 MB |
| 3 | Score the 8-bit version on sideways pictures | within 5 points of the same model upright, and at least 90% at follow distance (the marks of [[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]]) | done: 99.7% against 99.7% ([[projects/drone/findings/finding-158-the-8-bit-turned-detector-finds|finding 158]]) |
| 4 | Load it and time it on the chip | 14 results a second at 14 frames a second | done 2026-12-12: 14.0 a second, 66 ms of work a picture, as the stock one; 14.0 beside the ground speed with a quarter of the Pi busy |
| 5 | Teach the node the mounted camera ([[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]]): boxes and cut-outs turned, the tall picture's size and lens angles, the tilt | a turned clip gives the same tracks and lock as the upright one; a rolled follow in the simulator as good as the upright one | clips pass ([[projects/drone/findings/finding-157-the-node-reads-a-sideways-camera|finding 157]]); the rolled follow 6 of 6 ([[projects/drone/findings/finding-163-the-follow-flies-as-well-with|finding 163]]): done |
| 6 | Put it in the Pi's settings: `detector = camera`, the turned network, `camera_fps = 14` | the live run beside the ground speed holds 14 a second with the shirt checks on | in `node/config/bench.conf` since 2026-12-12 15:55; the live run waits for the Pi (H11, test 2) |
| 7 | Everything through the real camera's look ([[projects/drone/findings/finding-156-the-real-cameras-look-measured-and|finding 156]]), nobody needed: the rendered clips, the owner's real footage of 2026-12-03 (test only) and Gazebo's pictures, sideways, with the 8-bit detector | the marks of step 3 on each | 8 bits: 98.4% on the real footage, 100% on the clips by day and in dim light ([[projects/drone/findings/finding-159-the-8-bit-turned-detector-passes|finding 159]]); Gazebo's pictures 100% by day, 100% dim: done |

## To do it again for a new detector

1. `python tools/imx500/turn_model.py NEW.pt NEW_turned.pt --plain-pad`. Without `--plain-pad` it is exact, but the chip's converter cannot take the one-sided padding; with it there were 8.0 false boxes per 100 instead of 5.9, and as many people found. The name must hold "turned" (the exporter checks the layer count).
2. `tools/imx500/export_imx.py NEW_turned.pt 640 <calibration pictures>` in WSL. The calibration pictures are training stills cut to the tall shape and turned, as the chip will see (`sources/downloads/yolo/calib_turned_v3.2a/`); never a test set.
3. `tools/imx500/score_turned.py`, then `tools/imx500/package_on_pi.sh`, then `tools/pi_overnight/chip_speed.py` on the Pi.

If the camera is ever mounted another way, only this step changes: turn the detector the other way, or not at all.
