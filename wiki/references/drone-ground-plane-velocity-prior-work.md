---
title: >-
  Prior work behind a ground-flow velocity: scale from a known camera height (cars), velocity from flow on drones, obstacles from ground-plane misfits, and how height and attitude errors feed in
category: references
tags: [drone, ground-flow, optical-flow, homography, velocity, gps-denied, obstacle-avoidance, research]
sources:
  - conversation:2026-12-10
  - https://publications.ri.cmu.edu/storage/publications/pub_files/2011/9/ECMR2011.pdf
  - https://cseweb.ucsd.edu/~mkchandraker/pdf/cvpr14_groundplane.pdf
  - https://arxiv.org/pdf/1903.00912
  - https://ar5iv.labs.arxiv.org/html/2101.05995
  - https://rpg.ifi.uzh.ch/docs/IJRR15_Grabe.pdf
  - https://people.inf.ethz.ch/pomarc/pubs/HoneggerICRA13.pdf
  - https://ar5iv.labs.arxiv.org/html/1810.08704
  - https://arxiv.org/html/1612.06702v1
  - https://publications.ri.cmu.edu/transforming-camera-geometry-to-a-virtual-downward-looking-camera-robust-ego-motion-estimation-and-ground-layer-detection
  - https://pmc.ncbi.nlm.nih.gov/articles/PMC4813886
  - https://arxiv.org/html/2401.01445v1
  - https://docs.px4.io/main/en/advanced_config/tuning_the_ecl_ekf
  - https://lists.gnu.org/archive/html/paparazzi-devel/2014-03/msg00094.html
  - https://discuss.ardupilot.org/t/blueos-extension-for-optical-flow-and-precision-landing/136798
  - https://github.com/PX4/PX4-OpticalFlow
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  Every part of a ground-flow velocity has prior work, but not the combination: cars recover scale from camera height at 1.7 to 3.2% translation error; a downward drone camera gave 0.11 to 0.13 m/s velocity error with gyro derotation on an Atom; ground-plane misfits found obstacles with about 74% recall on small robots but hardly beyond 1 m. No result was found for one oblique forward camera with barometer height on a drone, or for a camera-only velocity fused into PX4.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Prior work behind a ground-flow velocity

> Researched 2026-12-10 by a helper agent; papers and pages were read through a summarising fetch tool unless marked "search". Nothing was run. The proposal that uses it: [[projects/drone/plan/ground-flow-velocity-proposal]].

## Scale from a known camera height (cars)

| Work | Result | Stated failure causes |
|---|---|---|
| Kitt and others, 2011 | scale from the known mounting height and pitch through a road homography; "no significant drift in scale" on runs of 600 and 1,405 frames; no error percentage | slope changes, objects inside the road region, moving traffic; asphalt had too few corners, so they matched patches in a top-down view |
| Song and Chandraker, 2014 | 3.21% translation error on the KITTI driving benchmark | sparse matches on a low-texture road are noisy, so several cues are fused |
| Zhou, Dai and Li, 2019 | in synthetic tests, scale error grows sharply once feature noise passes about 1 pixel at a small baseline; direct homography decomposition was worse than optimising over sparse points | long occlusion of the plane; non-planar road |
| Tian and others, 2021 | 1.72% average translation error on KITTI at 20 Hz on a laptop CPU | too few ground inliers, occlusion of a fixed region, moving objects, turns (up to 2.72%) |

## Velocity from flow on drones

| Work | Setup | Result |
|---|---|---|
| **Grabe, Buelthoff and Robuffo Giordano, 2015** | downward 752 by 480 camera, corner tracking, continuous homography, Intel Atom on board at 17 Hz | velocity error, mean and spread, at up to 0.6 m/s and 0.5 to 1.5 m height: vision only 0.134 and 0.094 m/s; with gyro rotation 0.117 and 0.093; with gyro and the plane's normal from gravity **0.113 and 0.088**. Images lagged the IMU by 100 ms and had to be compensated. A planarity check with outlier rejection improved velocity by 25% when objects partly covered the plane |
| PX4Flow (Honegger and others, 2013) | 64 by 64 block matching at 250 Hz, gyro flow subtracted, sonar for scale, camera pointing straight down | a 28.44 m indoor loop closed within 0.25 m; no velocity error figure |
| RaD-VIO, 2018 | downward camera, homography and rangefinder, 55 Hz on a Jetson TX2 | degrades in clutter; no figure in the text read |
| McGuire and others, 2016 | forward camera on a tiny drone | forward velocity from a level forward camera shows only as the picture spreading outward, which is noisy; they used stereo depth |
| Ke and Kanade, 2003 | a vehicle's forward camera turned, in software, into a virtual downward camera for ego-motion and ground detection | abstract only, no numbers; the nearest thing to this proposal's geometry |

- **Not found:** one oblique or forward camera with barometer height on a drone, with results.

## Obstacles from ground-plane misfits

| Work | Setup | Result |
|---|---|---|
| Lee, Yi and Cho, 2016 | camera 6.3 cm high, tilted 7.2 degrees, robot at 0.35 m/s | precision 81.4%, recall 74.4%, false positives 5.9%; **obstacles beyond about 1 m gave almost no signal**; thresholds need retuning per height and tilt |
| Xue and others, 2024 | homography from odometry and camera height; the robot moves more than 20 cm between frames | 74% of obstacle pixels found at 2% false positives; blur cut detections from 77% to 57%; small obstacles are hard |

- **Not found:** detection figures for this cue on a drone.

## How errors feed in

- **Barometer:** PX4's tuning guide shows the rotor wash raising pressure near the ground (a dip of about 6 m in its landing example). One informal user report of a common barometer chip: about 1 m of drift in 10 minutes at rest, about 2 m of shift within a minute round landing, 3 to 4 m over 15 to 20 minute flights. No peer-reviewed figure found.
- **Attitude:** Grabe measured the gravity direction to under 1 degree in accelerated flight, with a better IMU than an autopilot's. No motion-capture-checked figure for PX4 found.
- **The helper's arithmetic:** velocity error follows height error one for one (0.5 m at 2 m is 25%); 1 degree of pitch error changes a ground point's range by about 3.7% at 25 degrees below the horizon, more nearer the horizon.

## Fusing into an autopilot

- PX4 takes vision velocity only in the `ODOMETRY` message (`EKF2_EV_CTRL` bit 2); its own optical-flow path needs a downward sensor and a rangefinder. **No report of a camera-only velocity fused this way was found.**
- The nearest working case is on ArduPilot: a Pi 5 with a downward gimbal camera and a lidar, OpenCV flow at about 26 Hz; a 100 m flight without GPS went "pretty well", with no figures.
- A 2016 to 2018 thread on using a Raspberry Pi camera as a flow sensor reported no working result.

## Code

- `PX4/PX4-OpticalFlow` (BSD-3-Clause): block matching and OpenCV corner tracking, gives angular flow.
- `BlueOS-community/blueos-opticalflow` (GPL-3.0) and `intel-aero/aero-optical-flow` (BSD-3-Clause, archived): downward camera with a range sensor.
- **Not found:** a Pi 4 project doing ground-plane velocity with corner tracking and a homography.

## History

- 2026-12-10: page made for the ground-flow velocity proposal.
