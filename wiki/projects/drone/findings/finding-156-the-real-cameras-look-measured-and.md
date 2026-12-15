---
title: >-
  Finding 156: The real camera's look measured and made into a filter
category: projects
tags: [drone, finding, audit]
node: finding
id: 156
number: 156
status: recorded
sources:
  - "conversation"
created: 2026-12-12T16:38:19Z
updated: 2026-12-12T16:38:19Z
summary: >-
  The real camera's look measured and made into a filter
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 156: The real camera's look measured and made into a filter

*2026-12-12 11:28-11:40, the owner's AI Camera on the Pi. `tools/camera_look.py`; measurements in `tools/audit/results/2026-12-12/camera_look/`. Problems S5 and C12. Before this the camera's look in the renders was drawn from estimates (`sim/shirt_render/camera_model.py`).*

## What was measured

| | The real camera | How |
|---|---|---|
| Brightness curve | darker shadows and stronger contrast than a render: 30 becomes 14, 60 becomes 42, 160 becomes 176 (of 255) | the camera's own tuning file on the Pi |
| Sharpness | a clean edge rises over 2.76 px (10 to 90%); in the renders 1.58 px | the owner's photo of a room, 2026-12-11; one photo, the focus as set then |
| Noise at mid-grey (gain 1 / 4 / 16) | 0.6 / 1.2 / 2.2 levels of 255; less in bright parts | frame pairs of a still scene, the quieter third of 16 px blocks in each brightness band |
| Colour noise (gain 1 / 4 / 16) | 0.3 / 0.4 / 0.5 | the same |
| Neighbouring pixels' noise | goes together by 0.26 | the same |
| Indoors by day (about 130 lux) | gain 4, exposure 30 ms at 30 frames a second, 44-56 ms at 14 | the camera's own control |

- **It is a quiet, soft camera.** The renders' drawn noise (1-2 levels in daylight, to 5 in dim light) is on the high side; their sharpness is too good.
- **At 14 frames a second the camera may expose for longer** (up to about 70 ms). In dim light a turning drone will blur more than at 30. Outdoors by day it does not arise. Not tested.
- The filter's output measured the same way: edges 2.61 px, noise at mid-grey 0.74 / 1.23 / 2.27.
- Not measured: how the lens bends lines, the focus outdoors, colours against a chart, sun and flare.

## Record

- `noise_sweep.json`, `imx500_tuning.json` (a copy of the camera's public tuning file); `tools/pi_camera_view/noise_sweep.py`. No picture was kept from the noise measurement.

## Leads to

[[projects/drone/problems/S5-the-cameras-noise-is-not-measured|S5]]: the simulator's and the test sets' camera noise can use these. [[projects/drone/problems/C12-camera-noise-above-the-renders-range|C12]]: noise above the renders' range is not what this camera gives. The detector's score through it: [[projects/drone/plan/turned-detector]].
