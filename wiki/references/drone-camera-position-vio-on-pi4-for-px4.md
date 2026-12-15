---
title: >-
  Camera-and-IMU position for PX4 on a Pi 4: what monocular visual-inertial odometry has been run on small ARM boards, the IMU and camera problems, drift figures, and failure behaviour
category: references
tags: [drone, vio, visual-inertial-odometry, px4, raspberry-pi-4, gps-denied, position-estimate, research]
sources:
  - conversation:2026-12-10
  - https://ar5iv.labs.arxiv.org/html/2106.11857
  - https://discuss.ardupilot.org/t/a-small-vio-system-using-raspberry-pi-and-arducam-ov9281/103299
  - https://arxiv.org/html/2406.13345v1
  - https://www.github.com/rpng/open_vins/issues/435
  - https://arxiv.org/html/2511.09072
  - https://discuss.ardupilot.org/t/a-small-vio-system-using-openmv-ae3-and-raspberry-pi/145737
  - https://docs.px4.io/main/en/ros/external_position_estimation.html
  - https://docs.px4.io/main/en/config/safety.html
  - https://ar5iv.labs.arxiv.org/html/2007.11898
  - https://ar5iv.labs.arxiv.org/html/1804.06120
  - https://arxiv.org/html/2609.35482
  - https://arxiv.org/html/2611.21996
  - https://pmc.ncbi.nlm.nih.gov/articles/PMC7805963/
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  Position for control from one camera and the Pixhawk's IMU has been flown on a Pi 4 only on ArduPilot, with a global-shutter camera, 10 Hz output and no drift figures; PX4 wants 30 to 50 Hz. Good VIO drifts about 0.4 to 3% of distance on global-shutter or stereo data; nothing found for monocular, rolling shutter and a Pi 4 together, so the plan's camera-position gate stays an open measurement.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Camera-and-IMU position for PX4 on a Pi 4

> Researched 2026-12-10 by a helper agent. Pages were fetched through a summarising tool, so none was read as raw text end to end; four papers' PDFs would not extract and HTML mirrors were used; search-summary-only items are marked (S). Percentages marked "my arithmetic" are calculated from table values. Why it matters: [[references/drone-gps-for-boundary-only]] needs a position for control that does not come from GPS. The plan's version of this is checkpoint 4, item 5, in `docs/STAGED_PLAN.md`. Overview of GPS reliance: [[references/drone-gps-free-sensing-explained]].

## What has been run on a Pi 4

| System | Result | Source |
|---|---|---|
| HybVIO, mono "fast" setting | 33 ms a frame on a Pi 4 (one core) with mean RMSE 0.23 m on EuRoC; 100 features; not meant for production, GPLv3, takes recorded data only | arXiv 2106.11857 |
| VINS-Mono **flown** | Pi 4 8 GB, OV9281 global-shutter camera 640x400 at 20 fps, Kakute H7 on a 149 mm quad (ArduPilot): about half the CPU, latency about 50 ms, **pose output held to 10 Hz** ("pi 4 is not fast enough"), IMU 100 Hz; a user saw circular motions in loiter at 10 Hz; no drift figures | ArduPilot forum, 2023 to 2025 |
| VINS-Mono on a Compute Module 4 | 20 FPS, 162 ms an estimate; with feature tracking moved to an optical-flow sensor 50 FPS and 75 ms | arXiv 2406.13345 |
| OpenVINS stereo on a Pi 4 | diverged on a EuRoC sequence in one issue (still open); a 2026 paper cut features and ran it at 640x400, 20 Hz, saying the Pi "prevented reliable real-time VIO" at higher rates | open_vins #435; arXiv 2611.35124 |
| Pi 5 CPU stereo benchmark, ms a frame | Basalt 20.0, OpenVINS 50.2, VINS-Fusion 51.5, ORB-SLAM3 stereo-inertial 65.5, OKVIS2 128.6; ROVIO (mono) 18.9, filter update only | arXiv 2511.09072 |
| Kimera-VIO (modified) on a Compute Module 5, **flown** | OpenMV AE3 global-shutter camera, 21 FPS, IMU 215 Hz, exposure triggered on every tenth IMU sample; flew AltHold "looks ok"; no CPU figures | ArduPilot forum |

- **Not found:** Pi 4 numbers for ORB-SLAM3 mono-inertial, Basalt, DM-VIO, SVO Pro, OKVIS2 or msckf_vio. **No report of a Pi flying on VIO with PX4;** every flight report is ArduPilot.
- Against PX4: the plan cites PX4's docs for external position at 30 to 50 Hz. The one Pi 4 flight above gave 10 Hz. **Corrected 2026-12-10 from the v1.18.0 source:** 30 to 50 Hz is a recommendation; the estimator rejects vision samples only when they are more than 200 ms apart, so 10 Hz is fused ([[references/drone-vio-with-the-ai-camera-shutter-imu-rate-and-px4-limits]]).

## The IMU feed is the weak link

- Datasets use a 200 Hz IMU, hardware-triggered with the camera (TUM-VI). The Pixhawk is the only IMU this build has.
- Over MAVLink, `HIGHRES_IMU` defaults to 50 Hz (a 200 Hz request gave about 150 Hz on the ROS topic in one note); a Pixhawk 6C user on PX4 1.14.3 got about 50 Hz when asking for 200 Hz. **Corrected 2026-12-10:** 50 Hz is the Onboard link mode's default; the External Vision link mode streams every IMU sample (200 Hz by default), read in the v1.18.0 source and unmeasured on this Pixhawk ([[references/drone-vio-with-the-ai-camera-shutter-imu-rate-and-px4-limits]]).
- Over uXRCE-DDS, `sensor_combined` showed about 170 Hz in 1.14-era reports and a 200 Hz cap in 1.16; `vehicle_odometry` is listed at 100.
- **Not found:** a measured IMU rate for a 6C Mini over a serial link, or whether attitude-only input is workable for a VIO.
- **Time sync matters:** a user whose camera-IMU offset was over 0.17 s saw VINS diverge. PX4's `EKF2_EV_DELAY` can be left at 0 only with correct capture timestamps. The OV9281 author synchronised clocks with MAVLink `TIMESYNC` and libcamera timestamps.

## The camera

- Pi AI Camera (IMX500): modes 2028x1520 at 30 fps and 4056x3040 at 10 fps; field of view 66 by 52 degrees. The Pi docs do not state the shutter type; one vendor page says rolling. **Not found:** readout time or a hardware exposure trigger. (Later the same day: rolling confirmed by a second source, readout estimated at about 19 ms, no trigger pin in the driver; see the page linked above.)
- Every flown report above used a global-shutter camera. Readout time is observable but ignoring it can cause drift (S).
- PX4's VIO page says to point lenses down if possible and soft-mount the camera. Nothing found on a 25-degree down-tilt. Moving vegetation and under-canopy light cause tracking failures (S).

## Drift and scale

| Source | Drift |
|---|---|
| VINS-Mono 2017, mixed indoor and outdoor over 700 m, desktop | 0.88% of path |
| ORB-SLAM3 mono-inertial, TUM-VI outdoors (928 to 2656 m) | 0.4 to 2.8% (my arithmetic) |
| VINS-Mono, same outdoor sequences | 1.3 to 11% (my arithmetic); some systems diverged |
| ForVis 2026, under canopy, stereo cameras | median error 1.75 to 2.32 m; 1.8 to 3.1% path error; sensor choice mattered more than algorithm |
| One forest flight, OKVIS2 stereo on a Jetson | under 1 m over 226.7 m, the authors' rough estimate |

- Good systems on good data cluster at about 0.4 to 3%; bad runs reach 6 to 11% and some fail outright. Those results used global-shutter or stereo cameras. **The 5 to 10% drift allowance in the chat excerpt is above the typical reports and near the worst non-diverged runs, but a percentage budget does not cover divergence.** The plan's gate (under 1 m over 60 m, about 1.7%) sits inside the good-data range.
- **Scale:** monocular scale comes from the IMU being excited and is unobservable under constant velocity or acceleration (S). A 2026 preprint reports 9.2% scale error on straight lines (a ground robot, S). No slow-flight or hover scale measurement found.

## Failure behaviour

- VIO fails by losing tracking (ORB-SLAM3 declares itself lost under 15 tracked points, coasts on the IMU for 5 s, then starts a new map), by scale divergence, by featureless walls and by timing offset.
- PX4: a companion should publish `CompanionProcessStatus`; position loss trips on a timeout or on error above `COM_POS_FS_EPH`; in Position mode it falls back to Altitude, then Stabilized; in autonomous modes Return, then Land, then Descend. PX4 documents no scale-divergence detector, and a 1.14 forum report says estimates jump to zero when an external source drops.

## Resetting drift against a stored map

Poor under trees. Place recognition in forest: 87.5% and 72.9% first-guess recall on same-direction revisits a year apart, falling to about 10% on the harder measure and failing on reverse traversals (WildCross, 2026). NetVLAD under canopy matched 93.9% dry against dry but 30% against night, and the matches could not be turned into loop closures. No Pi 4 timing for any modern descriptor.

## Ultra-wideband beacons (an added purchase)

Boards cost about $44 to $52 each (S), accuracy is advertised at 5 to 10 cm and about 0.3 m under canopy on the ground (S), non-line-of-sight bias about 0.5 m, and anchors need surveyed positions. ArduPilot documents Marvelmind over serial; no PX4 guide found. It adds hardware, so it sits outside the build's sensor rule.

## What applies here (inference)

Camera-based position for control on a Pi 4 with the IMX500 camera and the Pixhawk's IMU is **not shown by any source found**: the closest flights are ArduPilot, global-shutter, 10 Hz, with no drift figures. It stays an open measurement (checkpoint 4, item 5), and the right first test is in simulation, where Gazebo gives the true odometry to add noise and delay to ([[references/drone-gps-for-boundary-only]]).

## History

- 2026-12-10: page made from the research session on boundary-only GPS and monocular obstacle sensing.
