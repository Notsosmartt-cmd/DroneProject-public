---
title: >-
  Onboard AI on a drone: Pi speed, accelerators and MAVLink control
category: references
tags: [drone, ai, raspberry-pi, mavlink, computer-vision]
sources:
  - conversation:2026-11-11
  - https://github.com/Qengineering/YoloV8-ncnn-Raspberry-Pi-4
  - https://docs.ultralytics.com/guides/raspberry-pi
  - https://ardupilot.org/dev/docs/raspberry-pi-via-mavlink.html
created: 2026-11-11T00:00:00Z
updated: 2026-11-11T00:00:00Z
summary: >-
  Measured detector speeds on Raspberry Pi 4 and 5, what accelerators cost and weigh in late 2026, how the Pi talks to ArduPilot and PX4, precision-landing parameters, simulation resources, and how to export a model and report latency honestly.
provenance:
  extracted: 0.65
  inferred: 0.25
  ambiguous: 0.1
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-11-11
---

# Onboard AI on a drone: Pi speed, accelerators and MAVLink control

> Source: vendor docs, benchmark pages, forums and repositories read on 2026-11-11, mostly through summarizing fetches, so exact figures are "per page". Items marked unverified could not be confirmed.

The owner has a Raspberry Pi 4 and a trained YOLO oyster detector (12,000 labeled images) that runs in a browser. The aim is a detector on the drone plus C++ code that sends flight commands. The existing plans are `docs/archive/7in_build_plan.md` and `docs/dog_patrol_project_plan.md`.

## Measured detector speed
Inference only unless stated.

- **Q-engineering NCNN table** (excludes camera grab, post-processing and drawing). Its clocks look above stock, and the author's TFLite page says the Pi 4 was "overclocked to 1925 MHz", so read these as best case.
  - YOLOv8n at 640: Pi 4 3.1 FPS, Pi 5 20.0 FPS. YOLOv8s at 640: 1.47 and 11.0.
  - NanoDet at 320: 13.0 and 43.2. PP-PicoDet at 320: 7.5 and 53.7.
  - YOLO-Fastest V2 at 352: 18.8 and 78.5. NanoDet Plus at 416: 5.0 and 30.0.
  - The repo was last pushed 2024-06-16.
- **Ultralytics, stock Pi 5, 640, FP32** (table is for YOLO26n): NCNN 67 ms (about 15 FPS), MNN 91.9, OpenVINO 104.6, LiteRT/TFLite 123.3, ONNX 126.0, PyTorch 299. Arm measured NCNN at 67.2 ms.
- **Pi 4 elsewhere:** a Habr test (Python, 640, undated) got YOLOv8n via ONNX Runtime at 1.9 FPS (2.0 with INT8) and NCNN INT8 at 2.0 FPS.
- **MobileNet-SSD v1 TFLite, 300x300, Pi 4:** 28 FPS overclocked on a 64-bit OS, 17 FPS on 32-bit. The page header says 24, so it contradicts itself.
- **YOLOv8n or YOLO11n at 320 on a Pi 4:** no measured number found. By pixel count 320 should be about 3 times faster than 640, an unverified estimate. One forum post reports YOLO11 with NCNN at 320 on a Pi 5 averaging about 30 FPS and found INT8 slower.
- **Camera to result:** no published Pi 4 or Pi 5 end-to-end measurement. Arm's INT8 YOLO11n on a Pi 5 at 640 shows p50 134.1 ms and p99 135.1 ms, apparently from stored images.

The owner's acceptance gate for a Pi 4 is in `docs/dog_patrol_project_plan.md`: at least 5 processed frames per second, median latency 250 ms or less and p95 400 ms or less.

## Accelerators and weight
- **Pi 4 and Pi 5:** Pi 5 draws about 9.8 W under stress, about 3.3 W idle, and wants a 5 V / 5 A supply. Pi 4 is about 6-8 W loaded (third-party, unverified). Weight: Pi 5 about 62 g, Pi 4 about 46 g (unverified).
- **Hailo (Pi 5 only):**
  - The original AI Kit is no longer in production.
  - AI HAT+ launched at $70 (13 TOPS) and $110 (26 TOPS); SparkFun lists the 26 TOPS board at $132. Current prices not confirmed.
  - AI HAT+ 2 (40 TOPS) was $130 at launch per two sources; Raspberry Pi's page showed $200, a conflict I could not resolve.
  - A user measured YOLOv8n at 61.9 FPS on a Pi 5 with Hailo-8L; the model zoo's 182 FPS is a raw-chip number.
  - Custom models need Hailo's own compile step.
- **Coral USB:** no discontinuation notice found; about $110-140 with some restock gaps in July 2026. Google's page said nothing on its status.
- **Luxonis:** sources conflict on OAK-D Lite. SparkFun and Botland call it discontinued, but Luxonis's shop sells it at $269 (up from $169 on 2026-07-09). It draws 2.5-3 W. The OAK-D SR rose from $229 to $329. OAK 4 models are $749-949 plus a $200 surcharge and weigh 325 g or more, too heavy for a small drone.
- **Jetson Orin Nano Super:** the dev kit rose from $249 to $399 in July 2026, with stock reported out. Weight not found.
- **Orange Pi 5 / Radxa (RK3588):** about 5-6 W, models need conversion to the RKNN format. Prices and weights unverified.

## Raspberry Pi AI Camera (added later on 2026-11-11)
- **On-sensor inference** (Sony IMX500): the detector runs on the camera, so the Pi only reads results. Ultralytics exports YOLOv8n and YOLO11n with `format="imx"` (INT8 only, input up to 640x640, about 8 MB on-camera memory; export needs Linux, Python 3.10-3.12 and Java 17; the final packaging runs on a Pi). Measured 58.8 ms per image at 640, about 16-17 FPS.
- **Works on the Pi 4**, which removes the Pi 4 speed-gate risk (3.1 FPS CPU-only), and on a Pi Zero 2 W (about a 51-56 g rig). Results reach the Pi over the camera cable and can be read in C++ (rpicam-apps) or Python (Picamera2).
- $74.95 at PiShop.us, $77 at Adafruit, $90.15 at SparkFun (with a Zero cable), all in stock on 2026-11-11.
- Keep 640 input for distant targets: at 15 m a dog is about 25x30 px at 640 but 12-15 px at 320.
- The owner has chosen to keep the Pi 4 as the companion computer. Details: [[references/drone-small-airframes-and-light-compute]].

## Talking to the flight controller
- **Wiring:** TELEM2 TX/RX/GND to Pi GPIO14/15 (`/dev/serial0`), crossing TX and RX, 3.3 V logic. Do not connect the 5 V pin; power the Pi from its own regulator. The Pi can draw 80 mA to 2.5 A. Enable the UART, disable the serial login shell, add `dtoverlay=disable-bt`, remove ModemManager, and test with MAVProxy before writing code.
- **ArduPilot parameters:** `SERIALx_PROTOCOL=2`, `SERIALx_BAUD=921`.
- **PX4 parameters:** `MAV_1_CONFIG=TELEM2`, `SER_TEL2_BAUD=57600` for MAVLink; the DDS route uses 921600.
- **Libraries:**
  - MAVSDK C++ is active (pushed 2026-11-10); its offboard plugin sends velocity setpoints and its docs cover only PX4. MAVSDK on ArduCopter is unverified, and a forum thread reports velocity calls misbehaving on ArduRover.
  - For ArduPilot in C++, plain MAVLink C headers are the safer guess (the research agent's judgment).
  - pymavlink and MAVROS are both active.
- **ROS 2:** PX4 uses the uXRCE-DDS bridge. ArduPilot's DDS is not in the standard build and is limited to H7 boards.
- **ArduPilot Guided mode:** send `SET_POSITION_TARGET_LOCAL_NED` with the velocity-only type mask 0x0DC7, re-sending about once a second. The vehicle stops after 3 seconds without a command. `MAV_FRAME_BODY_OFFSET_NED` gives velocity relative to heading. Yaw alone is not accepted.
- **PX4 Offboard:** needs a setpoint stream above 2 Hz, started before the mode switch. If it stops longer than `COM_OF_LOSS_T`, PX4 leaves offboard per `COM_OBL_RC_ACT`. Over ROS 2, `OffboardControlMode` is the keep-alive.
- **If the companion dies in flight:** ArduPilot's only automatic reaction is the 3-second velocity stop. The GCS failsafe (`FS_GCS_TIMEOUT`, default 5 s) watches ground-station heartbeats; whether companion heartbeats count is unverified. Keep an RC mode switch ready.
- **Update rate:** 10-20 Hz for velocity commands (the research agent's judgment).

## Follow, centering and precision landing
- **Follow and centering:** no standard design is documented. Suggested: normalized pixel error to body-frame velocity or yaw rate with P or PI control, a deadband and low-pass filter, capped speed and acceleration, and on target loss zero velocity for about 1 second, then hover, then hand back to the pilot.
- **ArduPilot precision landing:** `PLND_ENABLED=1`, `PLND_TYPE=1` for MAVLink `LANDING_TARGET` (IR-LOCK is type 2). It uses image angles plus a distance or rangefinder, sent at 2 Hz or more. Works in Land, the final stage of RTL and Precision Loiter. Lost-target handling comes from `PLND_STRICT`, `PLND_ALT_MIN`, `PLND_ALT_MAX` and `PLND_RET_MAX`; it assumes a stationary target.
- **PX4 precision landing:** needs `LANDING_TARGET` in the local NED frame (x, y, z only), so position must be estimated, not just angles. `PLD_BTOUT` is 5 s. Below 0.1 m descent continues regardless.
- **Marker speed on a Pi 4:** no direct AprilTag benchmark. OpenCV ArUco ran about 20 ms per 640x480 frame in a forum post. PhotonVision says ArUco is about twice as fast as its AprilTag pipeline.

## Simulation and example projects
- **ArduPilot:** `ArduPilot/ardupilot_gazebo` is active (pushed 2026-10-29); `iris_with_gimbal` streams camera video by GStreamer over UDP 5600. The ArduPilot docs have a ROS 2 launch for SITL plus Gazebo. No ready tutorial runs a detector on that stream.
- **PX4:** `make px4_sitl gz_x500_mono_cam` (or `gz_x500_mono_cam_down` with the `*_aruco` world for precision landing).
- **Projects:**
  - ArduPilot Visual Follow Me (GSoC 2024) uses a CSRT tracker and needs GPS; hardware testing was unfinished in September 2024, current status unverified.
  - `monemati/PX4-ROS2-Gazebo-YOLOv8` (no license) is quiet; `adityachintala/UAV-tracking-tank` is dormant since 2023.
  - `Qengineering/YoloV8-ncnn-Raspberry-Pi-4` is stale but a usable C++ NCNN example. `Tencent/ncnn` is very active.

## Getting the model onboard, and reporting latency
- **Export:** if you still have Ultralytics `.pt` weights, `yolo export format=ncnn imgsz=320`. Match `imgsz` to inference in multiples of 32, ideally trained at that size. INT8 needs calibration data; NCNN INT8 was reported unsupported in one comment and slower in another user's test. If you only have browser-format files, a conversion path was not confirmed; ONNX is the likeliest.
- **Check accuracy:** oyster mAP at 320 against 640 on drone-camera images. Small targets may not survive 320.
- **Camera:** always process the newest frame and drop stale ones. A CSI camera is preferred over USB, though the only evidence is an FPGA benchmark, not a Pi.
- **Honest latency:** timestamp at capture, after preprocessing, after inference, after post-processing and at MAVLink send. Warm up, then log at least 1,000 frames at steady temperature. Report median, p95, p99 and max, plus resolution, thread count, cooling, clocks and power supply. Check the total with a blinking LED filmed by a high-speed camera.

## Related
- [[concepts/flight-firmware-and-companion-control]]
- [[references/drone-parts-and-no-solder-assembly]]
- [[projects/drone/drone-project-overview]]

## Sources
- [Ultralytics: Raspberry Pi guide](https://docs.ultralytics.com/guides/raspberry-pi)
- [Ultralytics: export](https://docs.ultralytics.com/modes/export/)
- [Q-engineering: YoloV8 NCNN on Pi 4](https://github.com/Qengineering/YoloV8-ncnn-Raspberry-Pi-4)
- [Q-engineering: NanoDet NCNN on Pi 4](https://github.com/Qengineering/NanoDet-ncnn-Raspberry-Pi-4)
- [Q-engineering: TFLite SSD on Pi](https://github.com/Qengineering/TensorFlow_Lite_SSD_RPi_64-bits)
- [Arm: YOLO26 runtime comparison](https://learn.arm.com/learning-paths/embedded-and-microcontrollers/yolo26-arm-runtime/compare-performance/)
- [Habr: YOLOv8 on Pi 4](https://habr.com/en/articles/822917)
- [Raspberry Pi: AI HAT+ 2](https://www.raspberrypi.com/products/ai-hat-plus-2/)
- [Hailo community: YOLOv8n real performance](https://community.hailo.ai/t/yolov8n-real-performance-didnt-expected-from-hailo-model-zoo-documentation/18904)
- [Luxonis: OAK-D Lite](https://shop.luxonis.com/products/oak-d-lite-1)
- [Luxonis: OAK 4 surcharge](https://shop.luxonis.com/pages/temporary-surcharge-oak-4-line)
- [CNX Software: Jetson price increase](https://www.cnx-software.com/2026/07/22/nvidia-increases-the-price-of-jetson-modules-and-devkits-by-up-to-101/)
- [ArduPilot: Raspberry Pi via MAVLink](https://ardupilot.org/dev/docs/raspberry-pi-via-mavlink.html)
- [PX4: Pixhawk and Raspberry Pi](https://docs.px4.io/main/en/companion_computer/pixhawk_rpi)
- [ArduPilot: Guided-mode commands](https://ardupilot.org/dev/docs/copter-commands-in-guided-mode.html)
- [PX4: Offboard mode](https://docs.px4.io/main/en/flight_modes/offboard)
- [MAVSDK C++ offboard guide](https://mavsdk.mavlink.io/v3/en/cpp/guide/offboard.html)
- [ArduPilot: GCS failsafe](https://ardupilot.org/copter/docs/gcs-failsafe.html)
- [ArduPilot: precision landing](https://ardupilot.org/copter/docs/precision-landing-and-loiter.html)
- [ArduPilot: MAVLink precision landing](https://ardupilot.org/dev/docs/mavlink-precision-landing.html)
- [PX4: precision landing](https://docs.px4.io/main/en/advanced_features/precland.html)
- [PX4: Gazebo vehicles](https://docs.px4.io/main/en/sim_gazebo_gz/vehicles.html)
- [ArduPilot GSoC 2024: Visual Follow Me](https://discuss.ardupilot.org/t/gsoc-2024-wrapping-up-visual-follow-me/123232)
- [ArduPilot Gazebo plugin](https://github.com/ArduPilot/ardupilot_gazebo)
