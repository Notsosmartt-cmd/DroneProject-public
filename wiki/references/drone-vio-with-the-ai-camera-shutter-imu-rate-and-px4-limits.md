---
title: >-
  VIO with the AI Camera and the Pixhawk's IMU: the camera's shutter and modes, which systems handle a rolling shutter, what happened to others who tried Pi rolling-shutter cameras, and what PX4 v1.18's source says about IMU rate and vision input
category: references
tags: [drone, vio, imx500, rolling-shutter, px4, imu, gps-denied, research]
sources:
  - conversation:2026-12-10
  - "local: PX4 v1.18.0 source in WSL (mavlink_main.cpp, HIGHRES_IMU.hpp, EKF/common.h, ekf.h, estimator_interface.cpp, params_external_vision.yaml)"
  - https://download.kamami.pl/p1204703-Arducam_B0566_IMX500_USB3_UVC_Camera_Product_Brief.pdf
  - https://pip-assets.raspberrypi.com/categories/1044-raspberry-pi-ai-camera/documents/RP-008147-DS-1-ai-camera-product-brief.pdf
  - https://raw.githubusercontent.com/raspberrypi/linux/rpi-6.12.y/drivers/media/i2c/imx500.c
  - https://www.raspberrypi.com/documentation/accessories/ai-camera.html
  - https://github.com/raspberrypi/picamera2/issues/787
  - https://raw.githubusercontent.com/HKUST-Aerial-Robotics/VINS-Mono/master/README.md
  - https://raw.githubusercontent.com/rpng/open_vins/master/config/euroc_mav/estimator_config.yaml
  - https://github.com/UZ-SLAMLab/ORB_SLAM3/issues/980
  - https://github.com/HKUST-Aerial-Robotics/VINS-Mono/issues/444
  - https://github.com/rpng/open_vins/issues/436
  - https://github.com/Eryk-Mozdzen/open_vins_example
  - https://discuss.px4.io/t/increase-stream-rate-of-highres-imu-message/4789
  - https://discuss.px4.io/t/time-sync-drift-between-jetson-and-pixhawk-using-micro-xrce-dds/47961
  - https://docs.px4.io/main/en/computer_vision/visual_inertial_odometry.html
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  The AI Camera has a rolling shutter, two sensor modes and no sync pin; of ten VIO systems checked only VINS-Mono both models a rolling shutter and estimates the camera-IMU time offset; every report found of VIO on a Pi rolling-shutter camera failed, mostly on timing. PX4 v1.18's source shows the IMU can be streamed at every sample (External Vision link mode), vision input is accepted down to 5 Hz, and velocity-only vision fusion keeps the local position valid.
provenance:
  extracted: 0.75
  inferred: 0.2
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# VIO with the AI Camera and the Pixhawk's IMU: what was verified

> Checked 2026-12-10. The PX4 part was read in the installed v1.18.0 source. The rest was read online by a helper agent through a summarising fetch tool ("search" marks items seen only in a search summary). Nothing was measured on the drone's own hardware. It corrects two points in [[references/drone-camera-position-vio-on-pi4-for-px4]] and feeds [[projects/drone/plan/gps-fence-only-design]].

## PX4 v1.18.0, read in the source

| Point | What the source says |
|---|---|
| **IMU rate to the Pi** | The TELEM2 link is in Onboard mode (`MAV_1_MODE` 2), which sets `HIGHRES_IMU` to 50 Hz. **External Vision mode (`MAV_1_MODE` 8) sets it to unlimited**, with the comment "for VIO", plus `TIMESYNC` at 10 Hz. The message is built from `vehicle_imu`, published at `IMU_INTEG_RATE` (default 200 Hz; 400 selectable). So the 50 Hz others reported is the Onboard default, not a limit. At 200 Hz it is about 15 kB/s (my arithmetic) of the link's 92 kB/s. External Vision mode also lowers other streams (attitude 20 Hz, global position 5 Hz), so the alternative is to stay in Onboard mode and have the node request the one message's rate. |
| **Lowest vision rate accepted** | `EV_MAX_INTERVAL` is 200 ms: samples more than 0.2 s apart are rejected, so the hard floor is **5 Hz**. The docs' 30 to 50 Hz is a recommendation. A 10 Hz estimate is fused. |
| **What can be fused** | `EKF2_EV_CTRL` bits: 0 horizontal position, 1 vertical position, 2 3D velocity, 3 yaw. |
| **Velocity alone keeps position valid** | The local position (and its velocity flag) is valid while any horizontal aiding source is active, and velocity sources count (`gnss_vel`, `opt_flow`, `ev_vel`). The global position is valid when, in addition, the origin has been set. So with only vision velocity fused, Offboard, Hold and Return have what they need; the position is integrated velocity and drifts. |
| **Loss of vision** | Each vision fusion is declared failing after 1 s without a good sample (`no_aid_timeout_max`). |

## The AI Camera (IMX500)

- **Rolling shutter:** stated in an Arducam IMX500 datasheet (read), and a Raspberry Pi engineer says all their modules except the Global Shutter Camera are rolling (search). Raspberry Pi's own brief does not say; Sony's page could not be read.
- **Modes:** 2028 by 1520 at 30 fps (binned) and 4056 by 3040 at 10 fps; nothing smaller. A 640 by 480 stream is a downscale of the binned mode.
- **Readout time:** not stated. **About 19 ms** in the binned mode, estimated from the kernel driver's constants; the same arithmetic reproduces 30 fps.
- **Frames while a network runs on the chip:** yes; the docs say it produces an image stream and an inference stream together.
- **Timestamps:** the frame's timestamp is the start of readout on the Pi's clock (general behaviour of the Pi's camera software; not confirmed for this camera).
- **No trigger or sync pin** in the driver (only LED and reset).

## Which systems handle a rolling shutter and a time offset

| System | Rolling-shutter model | Time offset estimated while running |
|---|---|---|
| **VINS-Mono** | **yes** (`rolling_shutter`, `rolling_shutter_tr`) | **yes** (`estimate_td`) |
| VINS-Fusion | no | yes |
| OpenVINS | no | yes (`calib_cam_timeoffset`) |
| ORB-SLAM3, ROVIO, SVO Pro, DM-VIO | no | no |
| OKVIS2, Kimera-VIO | no | fixed value only |
| Basalt | no | in offline calibration only |

Only VINS-Mono does both. For ORB-SLAM3, ROVIO and SVO Pro the "no" rests on their documents being silent, not on reading their code.

## What happened to others with Pi rolling-shutter cameras

No success and no drift figure was found; every report is a failure:

| Report | Outcome |
|---|---|
| ORB-SLAM3 mono-inertial, Pi 5, Camera Module 3, MPU6050 (2025) | the IMU never initialised, tracking lost repeatedly; no hardware sync |
| VINS-Mono, Camera Module 2, MPU9250 (2024) | would not initialise, then drifted; a 241 ms time offset; advice was to keep it under about 30 ms |
| OpenVINS, Camera Module 2, MPU9250, Jetson Nano (2024) | drift; the maintainer blamed IMU timestamps ("20ms difference is super big") |
| OpenVINS on a Pi 5, OV5647 | "does not work", blamed on long exposure and rolling shutter; the author moved to a global-shutter camera |

The named causes are mostly **timing** (offset and jitter between camera and IMU) and exposure, not the shutter distortion itself. One report of clock sync between a Pixhawk 6X and a companion saw the offset wander by tens of milliseconds.

## Not found

A PX4 flight on monocular VIO from a Pi 4 or 5; a report of velocity-only vision fusion from such a system (PX4's docs say only that vision velocity is "more reliable" when VIO and GPS disagree); a measured IMU rate on a Pixhawk 6C Mini; the accuracy of PX4's clock sync; the IMX500's true readout time.

## What it means here (inference)

- The IMU rate is a setting to measure, not a blocker. The clock sync and the camera's timing are the real risks.
- VINS-Mono is the first candidate for this camera, not OpenVINS (which has no rolling-shutter model).
- At the build's slow speeds the distortion is small: at a 30 degree-a-second turn the image shifts about 0.6 degree during a 19 ms readout, roughly 5 pixels at 640 wide (my arithmetic).
- A design should not need a full position from VIO to keep flying: see [[projects/drone/plan/gps-fence-only-design]].

## History

- 2026-12-10: page made for the owner's request to work out the best software-only way to rely less on GPS.
