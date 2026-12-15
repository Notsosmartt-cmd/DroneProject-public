---
title: >-
  Open datasets, detectors, trackers and AI Camera models for finding people from drones (checked 2026-12-10)
category: references
tags: [drone, person-detection, datasets, tracking, reid, imx500, search-and-rescue, github, research]
sources:
  - conversation:2026-12-10
  - https://github.com/ArtRuss/NOMAD
  - https://github.com/VisDrone/VisDrone-Dataset
  - https://github.com/miquelmarti/Okutama-Action
  - https://arxiv.org/abs/2209.00128
  - https://arxiv.org/abs/2408.11814
  - https://github.com/obss/sahi
  - https://github.com/FoundationVision/ByteTrack
  - https://github.com/Qengineering/NanoDet-Tracking-ncnn-RPi_64-bit
  - https://github.com/noahcao/OC_SORT
  - https://github.com/HonglinChu/SiamTrackers
  - https://github.com/KaiyangZhou/deep-person-reid
  - https://github.com/raspberrypi/imx500-models
  - https://github.com/SonySemiconductorSolutions/mct-model-optimization
  - https://github.com/Accenture/AIR
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  No public dataset is filmed at the build's 2 to 5 m forward view, so the renders stay the training source. NOMAD (real people hiding and lying down, with visibility labels, CC BY 4.0) is the nearest real test for a person half hidden by trunks. NanoDet-Plus on the AI Camera (Apache-2.0) with ByteTrack or OC-SORT (MIT) is a non-AGPL detector-and-tracker pair. Several well-known sets are non-commercial.
provenance:
  extracted: 0.75
  inferred: 0.2
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Open datasets, detectors, trackers and AI Camera models for finding people from drones

> Checked 2026-12-10 by a helper agent from READMEs, papers and the GitHub API; I spot-checked NOMAD. Nothing was downloaded or run. **Licence marks:** NC means no commercial use; AGPL or GPL means source must be released if the software is shared or served. Projects about detecting other aircraft were left out on purpose. Related: [[references/drone-open-autonomy-frameworks-planners-simulators]], [[references/drone-open-vision-navigation-and-avoidance]], [[references/drone-open-source-follow-me-projects]].

**The main finding:** none of these datasets was filmed at 2 to 5 m looking forward, so they cannot replace the Blender renders. At most they serve as a real-world check, or as extra examples of far-off and half-hidden people. Under the project's data rules, any of them would come in as its own pool, test-only unless the owner decides otherwise (`docs/DATA_POOLS.md`).

## Datasets of people from drones

| Name | What | Terms | Size, height, view | Fit for a 2 to 5 m forward view |
|---|---|---|---|---|
| **NOMAD** (2023 to 2025) | people hidden behind things, for search and rescue | CC BY 4.0 | 42,825 frames from 5.4K video, 100 actors walking, lying and hiding, 5 distances from 10 m; each box has one of 10 visibility levels | **the best real-world fit** for a person half hidden by trunks |
| Archangel | real, mannequin and Unity-rendered people | not found | real 15 to 50 m; synthetic 5 to 80 m all round, 4.4M images; standing, kneeling, lying | good for testing render-to-real and the effect of crouching |
| SynPlay (2026) | synthetic people from 3 drone views | not found; release unclear | 73k images, 6.5M people | shows rendered training is practical (inference) |
| Okutama-Action | people doing 12 actions | repo has no licence | 77,365 4K frames, 10 to 45 m, 45 or 90 degrees | fair: oblique views of people, but higher |
| VisDrone | detection, tracking, counting | **NC** (per mirrors; no licence file) | 261,908 frames and 10,209 stills, 2.6M boxes, 14 Chinese cities | partial; people are mostly tiny |
| WiSARD | wilderness search and rescue, colour and thermal | not found | 33,786 colour and 22,156 thermal images | partial: trees and brush |
| TinyPerson | very small, far-off people | **data NC**; no identifiable posting | ground and air | only for tiny distant people |
| HERIDAL | search-and-rescue stills | unclear (mirrors say CC BY) | about 1,650 images, 40 to 65 m | no: high, looking down |
| HIT-UAV | thermal | CC BY 4.0 | 2,898 images, 60 to 130 m | no: thermal and high |
| SeaDronesSee | people in open water | not found | 5 to 260 m | no: water |
| UAVDT; Stanford Drone | vehicles; campus from straight above | not found; **NC** | — | no |

## Small-object detection

| Name | What | Stars, last push, licence | For this build |
|---|---|---|---|
| SAHI | slices big images into tiles and detects on each | 5,640, 2026-12, MIT | helps with far-off people in a search; tiling multiplies the work, so it suits a hover more than the follow (inference) |
| Ultralytics | YOLO11, YOLO26 | 64,166, 2026-12, **AGPL-3.0** | what the build runs now |
| dronefreak/visdrone-yolo11 (s, m, x) | YOLO11 weights trained on VisDrone | 2026-11, **AGPL-3.0** | to compare against; no nano size |
| TPH-YOLOv5; QueryDet | small-object research detectors | GPL-3.0; MIT | too heavy for the Pi (inference) |

## Tracking

| Name | Stars, last push, licence | Notes |
|---|---|---|
| ByteTrack | 6,860, 2024-06, MIT | matches boxes without an appearance model: cheap on a CPU |
| Qengineering NanoDet and ByteTrack, ncnn, Pi 4 | 8, 2023-11, BSD-3 | its README gives Pi 4 speeds with tracking: NanoDet at 320 px 11.8 FPS, YOLOX at 416 px 7.2 FPS |
| OC-SORT | 1,170, 2026-04, MIT | built for targets hidden for a while and irregular motion |
| BoT-SORT | 1,594, 2024-08, MIT | corrects for camera motion; appearance model optional |
| BoxMOT | 8,341, 2026-11, **AGPL-3.0** | many trackers in one package |
| NanoTrack (SiamTrackers) | 1,664, 2023-10, Apache-2.0 | single-target tracker; OpenCV includes it as TrackerNano |
| TCTrack | 208, 2023-08, Apache-2.0 | single-target tracker made for drone video |

## Re-identification and clothing attributes

| Name | Stars, last push, licence | Notes |
|---|---|---|
| torchreid / OSNet | 4,959, 2026-01, MIT | `osnet_x0_25` is the small one; an INT8 build exists for the Pi 5; no Pi 4 timing found |
| Rethinking_of_PAR | 213, 2023-02, **no licence** | recognises attributes such as clothing colour; reference only |

## The AI Camera (IMX500)

| Name | Stars, last push, licence | Notes |
|---|---|---|
| raspberrypi/imx500-models | 156, 2025-07, per model | YOLO11n at 640 px (mAP 0.374, **AGPL**); **NanoDet-Plus at 416 px (mAP 0.332, Apache-2.0)**; EfficientDet-Lite0, SSD-MobileNetV2 (MIT), a pose model |
| picamera2 | 1,258, 2026-11, BSD-2 | example scripts for models on the IMX500 |
| Sony Model Compression Toolkit | 452, 2026-12, Apache-2.0 | prepares models for the IMX500 |
| yokoyan-robotics/raspberry-pi5-imx500-yolo | 16, 2025-08, MIT | step by step: YOLO export, package, demo |

No drone project using the IMX500 was found.

## Search-and-rescue code

Accenture/AIR (42 stars, 2022-03, Apache-2.0): a RetinaNet person detector trained on HERIDAL. NOMAD's repository has code for a loss shaped by how people search (WACV 2025).

## What applies here (inference)

1. **NOMAD** as a real test of "half hidden, lying, crouched" for checkpoint 3's search data version. It would enter as a test-only pool.
2. **NanoDet-Plus on the camera, with ByteTrack or OC-SORT**, is a fully non-AGPL detector-and-tracker pair, if the AGPL of YOLO11n ever matters. The node's current tracker and lock are its own.
3. **SAHI-style tiling** for far-off people, when the drone hovers at a look-round point.
4. **Archangel** to check whether the render pipeline transfers to real images, especially crouched poses (problem C20).
5. **Avoid as training data unless the terms are cleared:** VisDrone, TinyPerson, Stanford Drone (all NC). Anything built on Ultralytics or BoxMOT carries AGPL.

**Not verified:** the licences of UAVDT, SeaDronesSee, WiSARD, Archangel and SynPlay; OSNet's time on a Pi 4.

## History

- 2026-12-10: page made on the owner's request for a wider search.
