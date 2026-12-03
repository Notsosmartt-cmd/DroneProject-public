---
title: >-
  Drone simulation setup, data views and the Pi 4's role
category: references
tags: [drone, simulation, px4, gazebo, raspberry-pi, ros2]
sources:
  - conversation:2026-11-22
  - https://docs.px4.io/main/en/dev_setup/dev_env_windows_wsl.html
  - https://docs.px4.io/main/en/dev_setup/dev_env_linux_ubuntu.html
created: 2026-11-22T00:00:00Z
updated: 2026-11-22T00:00:00Z
summary: >-
  How the PX4 simulation is put together on the owner's PC, how its data is viewed, when the Raspberry Pi 4 joins in, which OS the Pi runs and why, what this PC can run, and what ROS 2 is and why this build does not use it yet.
provenance:
  extracted: 0.4
  inferred: 0.5
  ambiguous: 0.1
base_confidence: 0.65
lifecycle: draft
lifecycle_changed: 2026-11-22
---

# Drone simulation setup, data views and the Pi 4's role

> Written 2026-11-22. Nothing here has been run yet. The phased plan with exit tests is `docs/SIM_PLAN.md`. Install commands go in `docs/SIM_SETUP.md` once they have worked. Hub: [[projects/drone/drone-project-overview]].

## The owner's PC (checked 2026-11-22)
- Intel i9-13900K, 64 GB RAM, NVIDIA RTX 5060 Ti (16 GB) and AMD RX 6700 XT.
- WSL2 with Ubuntu 24.04 installed. WSL sees 32 threads and 31 GB. The NVIDIA GPU shows inside WSL (`/dev/dxg`, `nvidia-smi`), and the Linux GUI (WSLg) works.
- gcc 13, cmake and ninja are installed in WSL. PX4, Gazebo, MAVSDK and QGroundControl are not installed yet.
- The PX4 docs (read 2026-11-22) list Ubuntu 22.04 and 24.04 as supported. 24.04 is their CI and release target, and it goes with Gazebo Harmonic.
- Two GPUs: if Gazebo renders black or slowly, the WSL graphics layer may have picked the AMD card. `MESA_D3D12_DEFAULT_ADAPTER_NAME=NVIDIA` is the usual fix. This is inferred and untested.

## How the simulation is built
- **PX4 SITL:** the real PX4 flight code (estimator, controllers, modes, failsafes, parameters) compiled for the PC. The Pixhawk's hardware is not simulated, but its flight logic is.
- **Gazebo Harmonic:** physics, simulated sensors (IMU, GPS, barometer, compass) and a camera. Model `gz_x500_mono_cam`: a 500 mm quad with a forward camera. PX4 has no QAV250 model, so the flight feel differs. The owner's node sends only velocity and yaw-rate setpoints and PX4 flies the airframe, so the node's logic carries over.
- **Ports:** PX4 speaks MAVLink over UDP, and an offboard program such as the MAVSDK node connects on port 14540. QGroundControl on Windows reaches SITL in WSL through a UDP link to the WSL `eth0` address on port 18570 (PX4 WSL page). That address changes whenever WSL restarts.
- **Camera frames** are published on a Gazebo topic (`gz topic -l` lists it). The node can read them directly through Gazebo's C++ transport library, with no ROS needed.
- **Start command:** `make px4_sitl gz_x500_mono_cam`.

## What carries over to the real drone
| Part | In simulation | On the real drone |
|---|---|---|
| PX4 logic, failsafes, parameters | Same code | Same version flashed on the Pixhawk 6C Mini |
| The owner's C++ node | Runs fully | Rebuilt on the Pi. Only the connection string changes, from UDP to the serial port wired to TELEM2. |
| Camera and detector | Gazebo camera, detector on the PC's GPU | Pi camera, detector on the Pi |
| Frame, motors, ESCs, battery | Approximated by the x500 | Tuned and proved in flight |
| RadioMaster Pocket | Real: a USB joystick into QGroundControl on Windows, for practice flying | The pilot's radio, through the R86C receiver |
| Receiver, power modules, wiring | Not simulated | Bench tests only |

**Design rule:** hide the camera behind one frame-source interface with three versions: the Gazebo topic, a network stream (Pi in the loop) and the Pi camera. The detector and controller code then never changes between them.

## How the data is viewed
- **Live:**
  - the Gazebo window (3D);
  - QGroundControl (map, attitude, battery, mode; Analyze Tools > MAVLink Inspector plots any value);
  - an OpenCV window from the node with the detector's boxes drawn on, also saved as video.
- **After a run:**
  - PX4 writes a `.ulg` log per flight under `build/px4_sitl_default/rootfs/log/`. PlotJuggler opens it.
  - The node writes a CSV per run, plotted with pandas and matplotlib.
  - Logs uploaded to PX4's Flight Review site are public unless marked private, so local tools come first.
- **Key plots:**
  - pixel error over time;
  - latency histogram (median and 95th percentile, from frame capture to command sent);
  - detector error against Gazebo's ground-truth target position, which is only possible in simulation;
  - a pass/fail table for the 10-run test.
- **Caution:** latency measured with the detector on the PC's GPU is not an on-board figure. Put the Pi's measured latency and frame rate into the sim (an added delay and dropped frames), then re-run the tests.

## When the Pi 4 is used
| Phase (from `docs/SIM_PLAN.md`) | Pi 4 |
|---|---|
| S1-S4: simulator, C++ offboard, scripted target, detector in the loop | Not needed |
| S5: Pi benchmark (any time) | YOLO11n and YOLOv8n on NCNN at 320 and 416 px, on recorded video. Gate: 5 FPS, 250 ms median, 400 ms p95. It decides Camera Module 3 or the AI Camera. Record the cooling fitted, because it changes the result. |
| S6: Pi in the loop | The node and detector run on the Pi, over Ethernet. The PC sends simulated frames to it and the Pi sends MAVLink back to SITL. WSL's private network address needs either an extra PX4 MAVLink stream aimed at the Pi or WSL mirrored networking. |
| S7 onward | Companion computer on the Pixhawk's TELEM2. Bench with props off first. |

## Decision: Raspberry Pi OS Lite (64-bit) on the Pi 4 Model B (2026-11-22)
- **Why:**
  - Camera Module 3 and the AI Camera are supported first on Raspberry Pi OS, through libcamera and the `rpicam` tools.
  - 64-bit runs NCNN and YOLO faster.
  - Lite has no desktop, which leaves memory and CPU for the detector; work on it over SSH.
- **Setup:**
  - In Raspberry Pi Imager, set the hostname, user, SSH key and time zone.
  - Connect by Ethernet and give the Pi a fixed address on the router.
  - Check the RAM with `free -h`; the Pi 4 came in 1, 2, 4 and 8 GB, and its size is not recorded yet.
  - Install build tools and OpenCV, then MAVSDK (built on the Pi, or an arm64 package if one exists).
  - The UART set-up for TELEM2 is in [[references/drone-onboard-ai-and-companion-computers]].
- **Not chosen:** Ubuntu Server, which is only worth it for ROS 2 (below). Its camera support is weaker.

## What ROS 2 is, and why this build skips it for now
- **What it is:** ROS 2 (Robot Operating System 2) is not an operating system. It is a set of libraries and tools that runs on Linux and lets a robot's software be split into separate programs, called nodes, that pass typed messages to each other. It is open source.
- **How it works:**
  - Nodes publish and subscribe to named topics (for example `/camera/image`) and call services.
  - The transport underneath is DDS, so nodes can sit on one computer or across a network.
  - A robot is a graph of small nodes: camera driver, detector, tracker, controller, logger.
- **What it is for:**
  - Reusing community packages: camera drivers, `cv_bridge` for OpenCV, Nav2 navigation, mapping and SLAM.
  - Recording and replaying every message with `ros2 bag`.
  - Viewing robot data in 3D with RViz.
  - Starting many programs together with launch files.
  - It is the common framework in robotics research and industry.
- **With PX4:**
  - PX4 links to ROS 2 through its uXRCE-DDS bridge: a client in the PX4 firmware, and an agent (`MicroXRCEAgent`) on the companion computer. PX4's internal topics then appear as ROS 2 topics.
  - Offboard control over ROS 2 uses `OffboardControlMode` as the keep-alive.
  - Gazebo bridges to ROS 2 through `ros_gz`.
- **Versions:** ROS 2 Jazzy is the long-term release for Ubuntu 24.04; Humble goes with 22.04. On a Pi it is best supported on Ubuntu, not Raspberry Pi OS. This is from general knowledge and not re-checked on 2026-11-22.
- **Why not now:**
  - The build needs one link from one program to PX4. MAVSDK over MAVLink does that with less to install and learn.
  - It also keeps the Pi 4's CPU and memory for the detector.
  - The MAVSDK route was chosen in the staged plan ([[concepts/flight-firmware-and-companion-control]]).
- **When it would pay off:**
  - several sensors or programs on board, mapping or navigation, recording runs for replay, or 3D views in RViz;
  - the survey demo, if detections must be tied to positions and replayed.
  - It could be tried on the PC side alone (Gazebo plus `ros_gz`) without changing the Pi.

## Related
- [[projects/drone/drone-project-overview]]
- [[references/drone-onboard-ai-and-companion-computers]]
- [[concepts/flight-firmware-and-companion-control]]
- [[journal/drone-qav250-bench-log]]
