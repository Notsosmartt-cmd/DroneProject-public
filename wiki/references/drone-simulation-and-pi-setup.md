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
updated: 2026-12-03T00:00:00Z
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

> Written 2026-11-22, updated 2026-12-03. Simulation phase 1 passed on 2026-12-03 (findings below). The phased plan, exit tests and local setup checklist are in `docs/SIM_PLAN.md`. Commands that have worked are in `docs/SIM_SETUP.md`. Hub: [[projects/drone/drone-project-overview]].

## Decision: one flight simulator, Gazebo with PX4 (2026-12-03)
- **Gazebo Harmonic with PX4 SITL** in WSL is the only flight simulator. **Blender** stays as the tool that renders labelled training images; it has no physics or PX4, so the two do different jobs rather than overlap.
- **Why not Isaac Sim with Pegasus:** Pegasus's install docs cover Ubuntu 22.04 (Isaac Sim 4.2 at the time; a release for Isaac Sim 5.1 exists), so Windows plus PX4 in WSL is untested; NVIDIA's requirements page names the RTX 4080 and 5080 class with 16 GB, and the RTX 5060 Ti has the memory but is a slower card; Pegasus's built-in worlds are grid rooms, a hospital, an office and a warehouse, and NVIDIA forum answers say outdoor scenes must be imported. It would be the one tool that both flies and makes realistic images, at the cost of a Linux install and moving the shirt, people and scenes over as USD.
- **How Blender compares:** Blender's Cycles traces light like a photograph; Isaac's RTX renderer is close to it; Gazebo's rendering is game-like. So the shirt classifier is judged on Blender renders and real video, and Gazebo tests flight behaviour and lock logic.
- **Moving assets:** Gazebo animated people ("actors") use COLLADA or BVH files, and Blender 5.3 no longer exports COLLADA (checked 2026-12-03), so the Blender walking people don't move into Gazebo directly. Static objects can go as OBJ or glTF (native glTF support is recent, per a 2026 Gazebo forum thread). Isaac Sim reads USD, which Blender exports, though shaders, particle grass and node-built geometry would need converting.
- **Ready-made worlds:** PX4 v1.18.0 ships default, aruco, baylands, forest, lawn, ridge, rover, walls, windy, moving_platform and some lab and underwater worlds; Gazebo Fuel has more models. None is a realistic park.
- **Downloaded 2026-12-03:** PX4 v1.18.0 source in WSL `~/PX4-Autopilot` (2.9 GB, all submodules). Its setup script (`Tools/setup/ubuntu.sh`, 251 lines) adds the Gazebo package source, installs Gazebo Harmonic and installs PX4's Python packages with `--break-system-packages`; `--no-nuttx` skips the Pixhawk firmware and ESP32 toolchains. It needs sudo, which in this WSL install asks for a password. The owner ran it on 2026-12-03 and it finished; it installed Gazebo Harmonic (Gazebo Sim 8.15.0, with development libraries). PX4 reads `PX4_GZ_WORLD`, `PX4_GZ_WORLDS`, `PX4_GZ_MODEL_POSE`, `PX4_GZ_STANDALONE` and `HEADLESS` when it starts Gazebo (`px4-rc.gzsim`), which lets the project keep its own worlds in the repo.

## First simulated flights: findings (2026-12-03)
- **Flights:** `make px4_sitl gz_x500` and `PX4_GZ_WORLD=lawn make px4_sitl gz_x500_mono_cam` each took off to the default 2.5 m, held and landed, disarming by themselves. Logs: one `.ulg` per armed period under `build/px4_sitl_default/rootfs/log/<date>/`, named in UTC.
- **Graphics card:** with no setting, Gazebo's renderer was `llvmpipe` (CPU). `GALLIUM_DRIVER=d3d12` moved it to `D3D12 (NVIDIA GeForce RTX 5060 Ti)` (from `~/.gz/rendering/ogre2.log`). With it, the real-time factor was 0.9999 with the window open, and 0.9995 headless.
- **Arming:** PX4 v1.18.0 defaults `NAV_DLL_ACT` to 2 and then refuses to arm with no ground station ("No connection to the GCS"). Set to 0 only for the phase 1 tests and set back; later phases have QGroundControl or the node as the link.
- **Two Gazebos:** a separately opened Gazebo window with a world loaded captured PX4's connection. `GZ_PARTITION=px4sim` keeps PX4's Gazebo on its own message network.
- **Camera (`x500_mono_cam`):** topic `/world/<world>/model/x500_mono_cam_0/link/camera_link/sensor/camera/image`; 1280 x 960 RGB; 1.74 rad (99.7°) horizontal field of view; fx = fy = 539.94 px; 30 Hz set in the model (delivered rate not measured).
- **Lawn world:** an empty flat green plane with a sky; the project world has to add people and objects.
- **Python access:** Gazebo's Python bindings (`gz.transport13`, `gz.msgs10`) come with Gazebo and can read camera frames.

## QGroundControl and logs: findings (2026-12-03, phase 2)
- **QGroundControl v5.1.5** for Windows from the stable download page; the installer is not code-signed, but its SHA-256 matched the official GitHub release. Its installer adds a firewall rule, and it listens on UDP 14550.
- **Connection without network changes:** PX4 is told to send to the WSL gateway address (the Windows host as WSL sees it) on port 14550: `mavlink start -u 14557 -r 4000000 -t <gateway> -o 14550`. QGroundControl connected at once and PX4 accepted it as the ground station. This replaces the PX4 docs' method (a UDP link in QGroundControl to the WSL address, port 18570) and makes mirrored networking unnecessary for now.
- **Confirming actions in v5.1.5:** takeoff, land and mode changes need the confirm button held, not clicked.
- **Position and Altitude modes** were refused with no joystick ("currently not available"): they need stick input. The guided actions (Takeoff, Hold, Land) work without one.
- **Logs:** simulation PX4 logs from startup to shutdown (`SDLOG_MODE` = 1), so a long session makes a large file (1,743 s, 387 MB). pyulog and matplotlib come with PX4's setup script; `tools/ulog_plot.py` plots height, climb rate, mode and arming. One `vehicle_status` sample had a bad timestamp, which the script filters out. (`SDLOG_MODE` = 1 means from boot until disarm.)

## Project world: findings (2026-12-03, phase 3)
- **Walking figures:** the Gazebo Fuel model "actor" by Mingfei (CC BY 4.0, 11.2 MB) has walk, run, sit and talk animations and is coloured by plain material colours, so a royal-blue top is a colour swap in `walk.dae` (its "sweater-green" material). Its jeans are dark blue: a colour check has to sample the torso.
- **World:** `shirt_lawn`, generated by `sim/gazebo/make_world.py` from PX4's lawn world: target on a 9 m arc (-35° to +35°, 1.0 m/s), a green-top figure crossing at 4.5 m, a box the target passes behind.
- **Actor positions are not published** by Gazebo Harmonic on the pose topics (the drone is): actors are placed from their script and the clock wherever they are drawn. Truth for the figures is computed from the script (`tools/actor_truth.py`) and matched the camera image within 1-3 px.
- **Gazebo smooths actor motion between sparse waypoints** (easing in and out of a 14 m leg, up to about 0.4 m off straight-line timing); a waypoint every 0.25 m removes it.
- **PX4's launcher resets `PX4_GZ_WORLDS`** to its own folder when it starts Gazebo, so a project world in the repo is run by starting Gazebo first and launching PX4 with `PX4_GZ_STANDALONE=1`.
- **Parameters by environment:** PX4's SITL start script applies `PX4_PARAM_<name>=<value>` variables as `param set`, which loads a parameter file without editing PX4.
- **Camera view:** the stock x500's front propeller shows in the top right of the forward camera's frame.
- **Gazebo window:** aborted once when started at the same moment as the server; starting it after the world runs avoided it.

## C++ node and offboard safety: findings (2026-12-03, phase 4)
- **MAVSDK v4.3.0** release `.deb` for Ubuntu 24.04 has no package dependencies and works unpacked with `dpkg-deb -x` into a home folder (two library links added by hand), so no sudo is needed. API: `Mavsdk{Configuration{ComponentType::CompanionComputer}}`, `add_any_connection`, `first_autopilot`, `Offboard::set_velocity_body`.
- **MAVSDK's Offboard plugin re-sends the last setpoint on its own** until `Offboard::stop()` (which also requests Hold) or until the plugin is destroyed. A node that "stops sending" by not calling it keeps PX4 in Offboard. The node destroys the plugin to go quiet without a mode request (pilot takeover), and calls stop() for a deliberate Hold.
- **PX4 v1.18 on node death:** killing or freezing a companion-type MAVSDK node gives "Connection to mission computer lost" and "Failsafe activated", then Hold (with `COM_OBL_RC_ACT` 5). 10 of 10 kill tests held at 2.15-2.26 m.
- **Pilot takeover:** switching PX4 out of Offboard is seen by the node within one 50 ms loop; it lets go and never re-requests Offboard.
- **Velocity setpoints alone** let the hover height creep down a few centimetres per session.
- Node loop on the PC: 20 Hz, median step 50.0 ms, 99th percentile 50.2 ms.

## The simulated drone
The simulation flies PX4's stock `x500_mono_cam` (a 2 kg, 500 mm quad with a forward camera), not a QAV250. How the model works and what a QAV250 model would take: [[references/drone-gazebo-vehicle-models]]. All the session's decisions with reasons: [[journal/drone-simulation-session-2026-12-03]].

## The owner's PC (checked 2026-11-22)
- Intel i9-13900K, 64 GB RAM, NVIDIA RTX 5060 Ti (16 GB) and AMD RX 6700 XT.
- WSL2 with Ubuntu 24.04 installed. WSL sees 32 threads and 31 GB. The NVIDIA GPU shows inside WSL (`/dev/dxg`, `nvidia-smi`), and the Linux GUI (WSLg) works.
- gcc 13, cmake and ninja are installed in WSL. On 2026-12-03 the PX4 source was downloaded and Gazebo Harmonic installed; QGroundControl v5.1.5 is installed on Windows; MAVSDK v4.3.0 is unpacked in WSL `~/opt/mavsdk`.
- The PX4 docs (read 2026-11-22) list Ubuntu 22.04 and 24.04 as supported. 24.04 is their CI and release target, and it goes with Gazebo Harmonic.
- Two GPUs: tested 2026-12-03. Gazebo did not pick the AMD card; it fell back to the CPU until `GALLIUM_DRIVER=d3d12` was set (findings above).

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
| 0-6: install, first flight, ground station, project world, C++ node, scripted target, detector in the loop | Not needed |
| 7: Pi benchmark (any time), then Pi speed fed back into the sim | YOLO11n and YOLOv8n on NCNN at 320 and 416 px, on recorded video. Gate: 5 FPS, 250 ms median, 400 ms p95. It decides Camera Module 3 or the AI Camera. Record the cooling fitted, because it changes the result. |
| 8: Pi in the loop | The node and detector run on the Pi, over Ethernet. The PC sends simulated frames to it and the Pi sends MAVLink back to SITL. WSL's private network address needs either an extra PX4 MAVLink stream aimed at the Pi or WSL mirrored networking. |
| 9 onward | Companion computer on the Pixhawk's TELEM2. Bench with props off first. |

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
- [[references/drone-gazebo-vehicle-models]]
- [[journal/drone-simulation-session-2026-12-03]]
