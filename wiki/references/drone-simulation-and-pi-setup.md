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
updated: 2026-12-04T00:00:00Z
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

## Scripted target and controller: findings (2026-12-03, phase 5)
- **Truth bridge:** a small Python program reads the drone's pose from Gazebo, computes the target's position from its script, projects it into the camera with the drone's full attitude, and sends it to the node over local UDP, standing in for the detector. Checked against camera frames: 2-4 px on the ground, 1-7 px hovering and turned 81°.
- **Height hold** (0.8 m/s per metre, capped 0.5 m/s) removed the phase 4 creep.
- **Lag:** with a proportional yaw controller the target trails the image centre while it walks; at 1 m/s on a 9 m arc the offset settled at about 0.21 of half the image width with gain 40 (mean 0.17), and about 0.18 with gain 50 (mean 0.15). The node's output filter, starting from zero, made the first half-second after Offboard the worst moment.
- **Gazebo memory growth:** the Gazebo window process grew to 26.9 GB in 40 minutes (walking figures, camera, D3D12 drawing) and exhausted WSL's 32 GB and swap, which starved PX4 ("link to PX4 lost" in the node). The server grew about 135 MB a minute. Cause and fix in the next section.
- **Faults:** hidden 0.5 s and 2 s recovered; 5 s stopped at 3 s with a Hold; 10 px noise and a 200 px jump stayed safe and in the band.
- **Box occlusion:** the first box hid the target 4.2 s per lap (at the end of the arc, including the turn), longer than the 3 s timeout; moved so it hides about 1.8 s twice per lap.
- **Result:** with gain 50 and a 0.2 s filter, 10 of 10 two-minute runs kept the target in the central 40% once locked on (first within 0.25 of centre, within 1.8 s of Offboard). Counting from the first sample inside the band, 9 of 10 in each full set: when Offboard begins with the target near the edge and moving outward, PX4's yaw-acceleration limit in this mode (`MPC_YAWRAUTO_ACC` 20°/s²) lets it drift out for about 0.3 s.

## Gazebo memory leak under WSL: cause and fix (2026-12-03)
- **Cause:** drawing through Mesa's `d3d12` driver under WSLg leaks memory in whichever Gazebo process draws, in proportion to what is drawn. Open upstream issue: gz-sim #2873 "Gazebo Harmonic WSLg memory leak" (opened 2025-04-23; NVIDIA cards; empty world nearly flat; software drawing flat). A 2026-10-03 comment there (RTX 5060 laptop, Ubuntu 24.04) found it d3d12-only, still present on Mesa 26.2.3, and no other hardware-drawn path under WSLg. No fix upstream yet.
- **Measured here** (server only, 2 minutes): walking figures + camera on the GPU 105 MB/min; the same in software 0.8 MB/min at real-time factor 0.999; camera without figures on the GPU 30 MB/min; figures without a camera 0. Animated, skinned figures make the leak much faster.
- **Fix:** `run_sim.sh` draws the server (and so the drone's camera) in software (`GALLIUM_DRIVER=llvmpipe LIBGL_ALWAYS_SOFTWARE=1`). A 180 s tracking flight with PX4: server memory flat (1,234 → 1,235 MB), real time, about 5.5 CPU threads. The window (`gz sim -g`) still draws on the GPU and still leaks: open it to watch, close it for long runs.
- **Later on 2026-12-03 (full detail in [[references/drone-gazebo-wsl-memory-leak]]):**
  - **Window, 120 s each:** on the AMD card it grows about 165 MB a minute at 113 fps; on the RTX card about 750 MB a minute at 101 fps; in software it doesn't grow, at 11 fps. The window now draws on AMD by default.
  - **Where it grows:** an allocation tracer put the growth in the Direct3D 12 layer below Mesa: NVIDIA's WSL driver on NVIDIA, Microsoft's `libd3d12.so` on AMD.
  - **Cause, confirmed:** a command-signature cache bug in Mesa's d3d12 driver (Mesa issue 16690, fixed in Mesa 26.2.7; Ubuntu ships 25.2.8). A one-byte patch to a private copy of Ubuntu's Mesa stopped the growth on both cards (754 → 0 MB/min on the RTX card, 127 → 0 on AMD), and the frame rate rose. The window and the server now both draw on the AMD card with a local Mesa 26.2.8 build (`~/opt/mesa-26.2.8`, `sim/gazebo/build_mesa.sh`, chosen by `sim/gazebo/mesa_env.sh`; 2026-12-04), which has the fix. The server's CPU use fell from about 6.4 threads to 0.6-0.8, the camera runs at its full 30 fps, and the real-time factor holds at 1.00, so the dips came from software drawing (2026-12-04).- Other Gazebo memory reports found, not ours: thermal and segmentation camera sensors leaking message headers (gz-sensors #638, fixed 2026-07), the bounding-box camera (gz-sensors #624, fixed), and the Python transport bindings in a valgrind report (gz-sim #2825, open; the truth bridge stayed at about 11 MB).

## Flying the simulated drone by hand
- **How the simulated flight works:** PX4 SITL is the real flight software running on the PC. Gazebo simulates physics and sensors (IMU, barometer, magnetometer, GPS, camera); PX4 reads them, runs its estimator and controllers, and sends motor speeds back; Gazebo turns those into thrust (lockstep, so the two stay in step). Commands reach PX4 over MAVLink from QGroundControl (buttons, modes, sticks), from the PX4 shell, or from the node (MAVSDK).
- **Live stick control** goes through QGroundControl as MAVLink manual-control messages; PX4 SITL already sets `COM_RC_IN_MODE` 1 (joystick over MAVLink). Options, per the QGroundControl 5.1 docs:
  - on-screen thumbsticks: Application Settings > General > Virtual joystick;
  - a USB gamepad or joystick: Vehicle Setup > Joystick, calibrate (joystick is enabled at the end of calibration), map buttons to flight modes;
  - the RadioMaster Pocket by USB in EdgeTX's USB joystick mode, which appears as a generic joystick (reviews of the Pocket); the cable must carry data. Use the radio's **top** USB-C port: through the bottom port Windows reported "Device Descriptor Request Failed" on every cable and PC port tried; through the top port it lists a HID game controller, VID 1209 PID 4F54 (2026-12-03). Step list in `docs/SIM_SETUP.md` (phase 2). Calibrated in QGroundControl 5.1 (Q icon > Vehicle Configuration > Joystick) on 2026-12-03, and PX4 received the sticks (QGroundControl sent them once its Fly View was open). The Pocket's switches arrive as channels 5-8, not buttons, so modes are chosen in QGroundControl for now. In real flight the Pocket talks to the Pixhawk through the receiver, and QGroundControl is only needed for setup at home.
- **Starting the simulation from a script:** without a terminal, PX4's shell spun on end-of-file and wrote 150 MB of log in seconds; `run_sim.sh` now feeds it an endless input in that case.
- With sticks connected, Position and Altitude modes become available (they were refused in phase 2 for lack of stick input).
- **First hand flights (2026-12-03), from the PX4 logs:**
  - **21:33:** armed 11 s and never left the ground; PX4 disarms an armed drone that doesn't take off.
  - **21:37:** 130 s, Takeoff then Position, up to 20.5 m and 10.1 m out, 3.1 m/s, 30° tilt. Passing 20 m tripped the simulation geofence (`GF_MAX_VER_DIST 20`, `GF_ACTION 3`): Hold, then Return, landing at the takeoff point.
  - **21:43:** 156 s in Position, up to 17.0 m and 22.0 m out, 4.7 m/s, 37° tilt, landed at 0.7 m/s.
  - Both flown logs are copied to `sim/flights/logs/` (not in git).
- **Reviewing flights:** `python3 -P tools/flight_review.py` prints a summary per armed period and saves a picture (track by mode, height, speed, sticks) to `sim/flights/`: modes and time in each, height, distance, speeds, tilt, stick use, touchdown, failsafes with cause. The simulated battery drains to 50% in about a minute and stays there (`SIM_BAT_DRAIN` 60 s), so it says nothing about real flight time.
- **Chase camera:** `sim/gazebo/chase_cam.sh [behind] [above]` (default 4 m and 1.5 m, started by `run_sim.sh` and `reopen_window.sh`). It sends a `gz.msgs.CameraTrack` FOLLOW message on `/gui/track`, so the window's view stays behind the drone and turns with it. Gazebo's CameraTracking plugin follows in the drone's own frame, so the view also bobs a little when the drone tilts; Esc stops following.
- **In real flight QGroundControl is not needed:** the Pocket flies the Pixhawk through the R86C receiver, and the flight-mode switch (including Offboard for tracking) is set up once at home in QGroundControl over USB. Without a screen there is no live map or battery readout; PX4's own low-battery action and a timer on the radio cover that.

## Turning tracking on and off in flight (built 2026-12-03, simulation only)
- **Flow:** take off and fly by hand in Position mode; the node (`standby = true`) streams zero setpoints so PX4 will accept Offboard; flip a switch (radio or QGroundControl) to Offboard and the node tracks, holding the height it was engaged at; flip to any other mode and the pilot has it at once (the node sends no mode request). The same switch re-engages it as often as wanted. A 3 s target loss asks PX4 for Hold and returns to waiting; only a lost link ends the run. PX4 grants Offboard only while setpoints arrive, and the pilot's mode switch always wins.
- **Guard:** after a drop the node will not engage again until PX4 has been seen out of Offboard, and it streams zero setpoints only while PX4 is out of Offboard, so a Hold request still in flight cannot re-engage it or keep PX4 in Offboard.
- **Simulation test** (`node/tests/standby_test.sh`, stand-in pilot switching modes from the PX4 shell, Hold standing in for Position): 15 of 15 checks. Three engagements, each back within 0.25 of centre within 2.4 s (the slowest after 7 s in Hold with the target walking on, starting 0.70 off centre), then every tracked sample inside 0.4. Default stays off (`sim.conf`); kill tests 6 of 6 after the change. Not yet tried with real sticks.
- **"Walking away":** the person being followed is the pilot, radio in hand. Following by walking needs forward motion (the slow-follow stage, `forward_enabled`); it works in simulation since 2026-12-08 (next section) but has not been tried with real sticks. On the real drone, losing the radio link still triggers PX4's radio-loss failsafe (the radio exception for Offboard is simulation-only).
- PX4 also has a built-in Follow Target mode that follows the ground station's GPS; it is not vision-based and is not what the project is demonstrating.

## Start-up fix and slow follow: findings (2026-12-08, phase 8A)
All at the Pi's speed imitated on the PC (about 7.7 frames a second, about 230 ms frame to command). Full record: `docs/SIM_SETUP.md`, phase 8A.
- **Why the yaw loop overshot from a large offset:** it steered on a frame about a quarter of a second old while the drone kept turning. Fix: correct each sighting by the turn made since its frame, using PX4's heading. Starts 0.3 or more off centre: worst overshoot 0.21 (was 0.40), settled in a median 2.4 s (was 7.0 s).
- **How the drone judges distance:** from the bottom edge of the person's box (where the feet meet the ground), the camera's height and the drone's tilt, checked against the box's height for a 1.8 m person. If the two disagree, part of the person is hidden and that frame gives no distance. In simulation the estimate was within about 0.1 m of the truth. It assumes level ground.
- **How it follows:** it works out where the person is on the ground, fits their walking speed over 1.5 s, matches that speed, and closes the gap to 9 m at 0.4 m/s per metre (1.5 m/s forward cap, 0.5 m/s back, gentle 0.5 m/s² changes). Result: 5 of 5 three-minute follows in the `shirt_follow` world (an 88 m loop with stops, a crosser and a box), 128-131 m flown each, median distance 9.7 m, no switch to another person.
- **A forward camera tips with the drone:** a quad leans to speed up or brake, which moves a distant person 50-150 px in the picture between two of the Pi's frames, enough to lose a small box. Fix: the tracker shifts its tracks by the camera's own turn and tilt before matching. Worth remembering for the real drone, which also tilts in wind.
- **Someone passing behind the target** can take a merged box and slide the track onto themselves; the colour check is slow to object when that person is small. Fix: a jump in the target's ground position no walker could make casts doubt on the lock.
- **Plain yaw tracking still passes:** the phase 6 test again with all of this, 10 of 10.
- **Software drawing is too slow now:** with the camera and figures Gazebo's software drawing runs at 0.69-0.79 of real time, and since the node's timers run on the real clock, hides then outlast its 3 s limit. Timed tests need drawing on the graphics card (about 3 hours on 2026-12-08 without a crash); check the real-time factor.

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
  - The owner's Pi has 4 GB (`free -h`, 2026-12-04).
  - Install build tools and OpenCV, then MAVSDK (built on the Pi, or an arm64 package if one exists).
  - The UART set-up for TELEM2 is in [[references/drone-onboard-ai-and-companion-computers]].
- **Not chosen:** Ubuntu Server, which is only worth it for ROS 2 (below). Its camera support is weaker.

## The Pi on the bench: direct cable to the PC (set up 2026-12-04)
- **What it is:** a Raspberry Pi 4 Model B Rev 1.2 with 4 GB (3.7 GB usable), Raspberry Pi OS Lite 64-bit (Debian 12 bookworm, kernel 6.12), hostname `drone`, user `drone`, 29 GB SD card. 36.5 °C idle, no throttling flags.
- **Cable and addresses:**
  - It is on a direct Ethernet cable to the PC's 2.5 GbE port (link at 1 Gbps). The PC's side is fixed at 192.168.50.1.
  - Nothing hands out addresses on a direct cable, so the Pi sat without one and could not be found by name. The Pi now has a fixed 192.168.50.2/24 with no gateway or DNS (NetworkManager, "Wired connection 1"); it kept it through a reboot.
- **Login:** `ssh drone@192.168.50.2`. The PC also has a key for it (`~/.ssh/drone_pi`). `sudo` asks no password.
- **Internet:**
  - The Pi has no Wi-Fi set up. It reaches the internet through a small web proxy on the PC, `tools/pi_proxy.py`, which listens only on 192.168.50.1:3128 and needs no admin rights. It works only while it runs on the PC: `python -I tools/pi_proxy.py`.
  - The Pi's apt (`/etc/apt/apt.conf.d/80pc-proxy`), pip, git and curl (`/etc/environment`) point at it.
  - Tested: apt update from both repositories, git installed, HTTPS to PyPI and GitHub.
  - It carries web traffic only: no ping and no time sync. The clock and time zone (America/New_York) were set from the PC.
  - Windows' own connection sharing was not used: it would move the PC's port to 192.168.137.1, which the PC's hotspot already uses.
- **Found missing (2026-12-04):** no camera detected (none fitted). Since then the UART is set up for TELEM2 (`/dev/serial0` → `ttyAMA0`, pins 8 and 10, Bluetooth off), and MAVProxy, cmake and the detector runtime are installed.
- **Node libraries installed (2026-12-05):** OpenCV and libcamera development files, MAVSDK 4.3.0 (the PC's version, hash-checked) and the NCNN C++ library; ModemManager removed; Wi-Fi country set to US. The node builds on the Pi and its unit tests pass; a C++ check program runs the person detector with the same score as Python. Details in `docs/SIM_SETUP.md` (Phase 7).
- **Phase 6 vision pipeline (2026-12-05):** built in the node (`node/src/vision/`: Gazebo or video frames, YOLO11n through NCNN, a ByteTrack-style tracker, identity by truth, colour or the shirt classifier, and the lock-and-remember evidence score) and passed in simulation: 10 of 10 two-minute runs (colour identity), no switch to the crossing figure in 106 crossings, 12 of 12 back views held on memory alone (truth identity), 41 of 41 hides re-found within 3 s, out-of-view and node-kill faults end in a hover. Fixes found on the way: evidence capped at ±8 (it grew to hundreds at 30 frames a second), box size never extrapolated, overlap weighted by height similarity, weak boxes allowed to re-attach a recently lost track, and the hiding box narrowed so the detector loses the target for about 2 s. On the Pi 4 the same C++ pipeline ran 9.65 FPS at 320 px (INT8 ACIQ) and 6.19 at 416 px; tracker, colour check and lock took 0.16 ms a frame. Full results in `docs/SIM_SETUP.md` (phase 6).
- **Phases 7 and 8 (2026-12-06):** at the Pi's speed (about 9.7 frames a second, 100 ms after each frame) the float YOLO11n at 320 px passed 5 of 5 flights and the INT8 model failed (2 of 10, 1 of 5 at full speed, 0 of 5 with lower thresholds): it gives no box on a visible, half-hidden target. On recorded flights INT8's recall was 87% against float's 96% (lower thresholds lifted it to 95%, still failing live). On the Pi the float pipeline runs 8.63 frames a second, INT8 9.69. With the node and detector on the Pi, Gazebo and PX4 on the PC (frames over TCP as raw I420, a second MAVLink link from PX4 to the Pi), 10 of 10 flights passed: about 7.7 frames a second, 234-251 ms from frame arrival to command, no switches, 169 of 169 gaps re-found within 3 s. The frame feed cost the Pi about 10% of its detector speed (a real camera should cost less, unmeasured). Lock fixes found: frame-gap weighting of evidence, takeover of an empty locked track, engage with the target within 0.4 of centre. Open: the yaw controller overshoots from a large starting offset. Results in `docs/SIM_SETUP.md`.
- **PC stability (2026-12-05):** two Windows crashes (bugchecks 0x1E and 0x119, VIDEO_SCHEDULER_INTERNAL_ERROR) and one unexplained WSL stop within about an hour, all while Gazebo drew on the AMD card through WSL's D3D12 path with the locally built Mesa; the same setup ran for hours the day before. Software drawing avoids the card but brings real-time-factor dips (0.03-0.17 seen) that stall the world against the node's clock.
- **Still missing before the Pi goes on the drone:** the camera (and the node code that reads it, the tracker and the identity check, all SIM_PLAN phase 6); a way to set the clock in the field (no battery-backed clock; NTP does not pass the bench proxy); starting the node in standby at boot; protection for the SD card against power cuts (a lost or damaged card can now be replaced from the backup on B:, see below).

## Backups of the Pi's SD card (set up 2026-12-09)
- **Where:** `B:\DronePi-Backups\` on the PC, written by `tools/pi_backup/pi_backup.sh` from Git Bash over the direct cable. Restore steps: `tools/pi_backup/RESTORE.md`.
- **Full image** (`full`): the whole card, with the partition table and both partitions, read with `dd` and compressed with zstd on the Pi.
  - The root file system is frozen during the read, so the image is consistent, and a watchdog unfreezes it after 30 minutes regardless.
  - **Then shrunk to the used space** (`shrink_image.sh`, WSL, no sudo; the same steps as PiShrink: `resize2fs` to the minimum plus 1 GiB, cut the image, fix the partition table). It is kept as `.img.gz`, which Raspberry Pi Imager and balenaEtcher both read.
  - **The first one (2026-12-09):** the card was read in 13.9 minutes, with the Pi frozen for 13.5. Shrunk, it is 10,680 MiB on a card instead of 29.7 GB, and 2.6 GB compressed. The boot partition is byte-for-byte the original; root checks clean with the same 131,169 files.
  - After flashing it to any card of 16 GB or more, grow root with `raspi-config nonint do_expand_rootfs` (RESTORE.md step 4).
  - zstd carries the card off the Pi only because it is fast on the Pi's processor. Etcher does not read `.zst`, which is why the kept format is gzip.
- **Differential** (`diff`): GNU tar, measured against the file list saved at the image, so restore = full image + the newest differential.
  - Owners, permissions, ACLs and extended attributes are kept; deleted files are removed on restore.
  - The first ones were 58 MB in 13-61 s. About 50 MB of that is the boot partition, included whole every time because FAT gives tar nothing to compare.
- **Compression and differentials:** what goes in a differential is decided on the Pi from file data, before anything is compressed, so compression changes only the size. It does rule out finding changes by comparing compressed image files, which is why differentials are file-based.
- **Agents may run `diff` or `full` without asking** when one is due or the Pi has changed (owner, 2026-12-09; rule in the working rules, how-to in `tools/pi_backup/README.md`). There is no scheduled task, because the Pi moves.
- **Tracking:** every run, failed ones included, adds a line to `B:\DronePi-Backups\backup_log.csv` and keeps its console output in `logs\`. `pi_backup.sh status` shows the newest backups, their age and size, and whether one is due; `verify` checks every file against its checksum.
- **How often (recommended):**
  - **Differential:** at the end of any session that changed the Pi (installs, node builds, config, models) and after every field day, for the flight logs. At least weekly; `status` reports one due after 7 days.
  - **Full image:** monthly; before an OS upgrade or other large change; when a differential passes about 2 GB; and before the Pi goes on the drone. Never during a test: the Pi is frozen while it runs.
  - Nothing deletes old backups. Each full set is about 2.5 GB plus its differentials, and B: had 606 GB free.

## Finding: the first Pi power supply sagged under load (2026-12-04)
- **What happened:** a black 5.1 V USB-C supply with an inline on/off switch gave 12 under-voltage warnings. In a 60 s full-load test the CPU dropped to 600 MHz within 2 s. The temperature stayed under 50 °C, so it was not heat.
- **Fix:** an Apple 20 W USB-C adapter passed the same test (1,500 MHz in 61 of 61 samples, no warnings). Inline switches add contact resistance, a known cause of this; the supply itself was not tested apart from its switch.
- **Why it matters:** an under-volted Pi runs at under half speed, which would have failed the detector benchmark for the wrong reason. The Pi now logs throttle-flag changes to `/var/log/pi-power.log` and shows a notice at login.
- **HDMI to a TV** draws almost nothing and was not the cause. htop looks garbled on the TV because the bare text console lacks its Unicode characters (`htop --no-unicode` or a Terminus console font fix that); over SSH it is fine.

## Decision input: Pi 4 detector benchmark passed (2026-12-04)
- **Measured:** YOLO11n and YOLOv8n through NCNN on the Pi 4, one frame at a time, 1,000 frames of the window video after warm-up, clean power, 1,500 MHz throughout. Every number, with the timing breakdown and the heat soak timeline: [[references/drone-pi4-bench-metrics]]. Commands in `docs/SIM_SETUP.md` (Phase 7).
  - YOLO11n 320 px: 9.2 FPS, median 107 ms, p95 121 ms. YOLO11n 416 px: 5.7 FPS, 174 ms, 187 ms.
  - YOLOv8n 320 px: 8.6 FPS, 115 ms, 127 ms. YOLOv8n 416 px: 5.5 FPS, 181 ms, 197 ms.
- **Gate** (320 px: 5 FPS, 250 ms median, 400 ms p95): passed by both models with room to spare. Under the plan this points to Camera Module 3 rather than the AI Camera.
- **Rough detection check** on 31 hand-labelled frames: YOLO11n at 320 px found the wearer in 26, YOLOv8n at 320 px in 17; no boxes in 32 empty frames. Too few frames to settle the model, but YOLO11n was both faster and better here.
- **Heat soak:** 20 minutes on all four cores, flat at 56-59 °C from minute 2, no throttling. Cooling fitted not recorded yet.
- **Not measured yet:** the full loop (camera capture, tracker, shirt classifier, MAVLink) and temperatures inside the airframe.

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
