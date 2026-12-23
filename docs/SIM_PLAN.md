# Simulation plan: PX4 and Gazebo on this PC, then the Pi 4 and the Pixhawk on the bench

Written 2026-11-22; rewritten 2026-12-03 as a step-by-step plan from what is already installed. It expands Stage 0 of [STAGED_PLAN.md](STAGED_PLAN.md). Each phase has a "done when" test; there are no target dates. Phases 0 to 9 (with 8A, added 2026-12-08 for slow follow) serve checkpoint 1; phases 10 to 16 (added 2026-12-08, not built) serve the hide-and-seek checkpoints. Hour figures are estimates. Commands that have actually worked are copied into `docs/SIM_SETUP.md` as each phase passes.

## Decisions this plan rests on
- **One flight simulator:** PX4 SITL with Gazebo Harmonic, inside WSL2 Ubuntu 24.04. Blender stays the tool for training images (`sim/shirt_render/`). Reasons and the Isaac Sim comparison: the Tools section of STAGED_PLAN and `wiki/references/drone-simulation-and-pi-setup.md`.
- **What Gazebo is for:** the control loop, the lock rules, lost-target behaviour and failsafes, with the same PX4 code that will fly. Not for judging the shirt classifier: Gazebo's people look nothing like real footage.
- **PX4 v1.18.0** in simulation, and the same release flashed on the Pixhawk 6C Mini later.
- **MAVSDK (C++)** for the link from your node to PX4. No ROS 2 for now.
- **One detector backend everywhere:** YOLO11n exported to NCNN, so the node runs the same detector code on the PC and on the Pi (proposed; the Pi benchmark confirms the backend).
- **Model in simulation:** `gz_x500_mono_cam`, a 500 mm quad with a forward camera. PX4 has no QAV250 model. Your node only sends velocity and yaw-rate setpoints, so its logic carries over; flight feel and tuning do not.

## What is already done on this PC
| Item | State | Evidence |
|---|---|---|
| PC | i9-13900K, 64 GB, RTX 5060 Ti 16 GB, RX 6700 XT | Checked 2026-11-22 |
| WSL2, Ubuntu 24.04, systemd on, WSLg | Working; WSL sees 32 threads, 31 GB, 938 GB free | Checked 2026-12-03 |
| RTX 5060 Ti visible inside WSL | `nvidia-smi` in WSL lists it with 16,311 MiB; `/dev/dxg` present | Checked 2026-12-03 |
| PX4 source v1.18.0 | `~/PX4-Autopilot` in WSL, all submodules, 2.9 GB | Downloaded 2026-12-03 |
| PX4 setup script | `Tools/setup/ubuntu.sh --no-nuttx` ran to the end; the owner entered the sudo password | 2026-12-03 |
| Gazebo Harmonic | Gazebo Sim 8.15.0 (`gz sim --version`), development libraries included | 2026-12-03 |
| PX4 Python packages | Import checks pass | 2026-12-03 |
| PX4 SITL build | `make px4_sitl_default` built all 1,196 steps in 146 s; `build/px4_sitl_default/bin/px4` exists | 2026-12-03 |
| PX4 models and worlds | v1.18.0 ships `x500`, `x500_mono_cam`, `x500_mono_cam_down`, `x500_depth` and others; worlds default, aruco, baylands, forest, lawn, ridge, rover, walls, windy, moving_platform and some lab and underwater worlds | Listed 2026-12-03 |
| Detector and classifier weights | `sources/downloads/yolo/yolo11n.pt` and `yolo11n-cls.pt` (official releases); first shirt classifier at `sim/shirt_render/synthetic_data/v1_2026-12-02_first_synthetic_set/model/shirt_cls/weights/best.pt` (flawed: accepts many blank-print shirts) | Not in git |
| Python with Ultralytics on Windows | Used for the classifier work; can export models to NCNN | 2026-12-02 |
| C++ node skeleton (phase 4) | MAVSDK v4.3.0 in `~/opt/mavsdk`; `node/` with controller, safety state machine, CSV log; unit tests pass; 10 of 10 kill tests | 2026-12-03, `docs/SIM_SETUP.md` |
| Project world and start script (phase 3) | `shirt_lawn` with a blue-top target, a green crosser and a hiding box; `run_sim.sh`; `sitl.params`; figure truth from `tools/actor_truth.py` | 2026-12-03, `docs/SIM_SETUP.md` |
| QGroundControl v5.1.5 (phase 2) | Installed on Windows; arms, takes off, changes mode and lands the simulated quad; logs plotted with `tools/ulog_plot.py`; joystick not yet | 2026-12-03, `docs/SIM_SETUP.md` |
| First simulated flights (phase 1) | Takeoff, hover at 2.5 m and landing in the default and lawn worlds; Gazebo drawing on the RTX card with `GALLIUM_DRIVER=d3d12`; camera topic and settings recorded; two `.ulg` logs | 2026-12-03, `docs/SIM_SETUP.md` |
| Not yet | NCNN, the detector and tracker in the node, the Pi 4 set up | |

## How the pieces connect
```
Windows                               WSL2 (Ubuntu 24.04)
-------                               -------------------
QGroundControl  <-- UDP 18570 -->     PX4 SITL (v1.18.0)  <-- gz transport -->  Gazebo Harmonic
(map, modes,                          |  MAVLink UDP 14540                        world, physics,
 joystick)                            v                                           camera, actors
                                      Your C++ node (MAVSDK)  <-- camera frames (gz transport) --
                                      detector, tracker, identity, controller, safety, CSV log
```
- PX4 and Gazebo talk over Gazebo's message bus. Camera images are a Gazebo topic; `gz topic -l` gives the exact name (expected to look like `/world/<world>/model/x500_mono_cam_0/link/camera_link/sensor/camera/image`).
- Your node connects to PX4 at `udpin://0.0.0.0:14540`. The connection string lives in a config file, so moving to the Pi or the Pixhawk serial port changes only that file.
- WSL's default networking puts Linux behind its own address, which changes on restart. Phase 2 decides between that and WSL's mirrored networking.

## Files this plan adds to the repo
| Path | Contents |
|---|---|
| `sim/gazebo/worlds/` | The project's own worlds (SDF): a lawn with walking figures on known paths |
| `sim/gazebo/models/` | Local copies of models it uses, such as a recoloured walking figure |
| `sim/gazebo/params/sitl.params` | Simulation parameters: offboard-loss timing and action, geofence, speed limits |
| `sim/gazebo/run_sim.sh` | One command to start PX4 and Gazebo with the project world and parameters |
| `sim/gazebo/stop_sim.sh` | Stops PX4 and the Gazebo it started (added in phase 1) |
| `tools/gz_grab_frame.py` | Saves one Gazebo camera frame (added in phase 1) |
| `tools/ulog_plot.py` | Plots height, climb rate, mode and arming from a PX4 log (added in phase 2) |
| `sim/gazebo/make_world.py` | Generates `shirt_lawn.sdf` and the figure models from the Fuel download (added in phase 3); with `--layout <scene>` it builds the Gazebo copy of a Blender scene from its layout (phase 10A step 2, added 2026-12-08) |
| `node/tests/kill_test.sh` | The phase 4 kill tests (added in phase 4) |
| `tools/truth_bridge.py` | The target's true camera position sent to the node, with fault options (added in phase 5) |
| `tools/score_runs.py` | The pass/fail table from node CSVs (added in phase 5) |
| `node/tests/track_test.sh`, `node/tests/fault_test.sh` | The phase 5 tracking runs and fault tests (added in phase 5) |
| `node/tests/standby_test.sh` | Tracking on and off by mode switch, three engagements (added after phase 5) |
| `tools/plot_run.py` | Plots a node CSV: target offset, yaw command, state (added in phase 4) |
| `tools/actor_truth.py`, `tools/gz_poses.py` | True positions of the walking figures (from their scripts) and of models such as the drone (from Gazebo) (added in phase 3) |
| `node/` | The C++ node (CMake): frame sources, detector, tracker, identity check, controller, safety, MAVSDK link, logging, unit tests |
| `node/config/` | Connection strings, caps, timers and model paths, one file per setup (sim, Pi in the loop, bench, flight) |
| `node/tests/startup_test.sh`, `tools/score_startup.py` | Start-ups with the target well off centre, scored for overshoot and settling (added in phase 8A) |
| `node/tests/follow_test.sh`, `tools/score_follow.py`, `sim/gazebo/worlds/shirt_follow.sdf` | Slow follow in simulation and its score against the truth (added in phase 8A) |
| `sim/gazebo/scene_inventory.py` | Read-only count of what a Blender scene holds (added 2026-12-08 for phase 10A) |
| `sim/gazebo/scene_layout.py`, `tools/layout_check.py` | Phase 10A steps 1 and 3: the layout exporter and the copy check (written 2026-12-08) |
| `tools/scene_flight.sh`, `tools/gz_rate.py` | Takeoff, hover and landing in a scene copy, with the real-time factor and the camera's frame rate (added 2026-12-08) |
| `sim/gazebo/models/qav250/`, `sim/gazebo/params/qav250.params`, `tools/model_flight.sh` | Phase 10 step 4: the QAV250 model (estimated inputs) and its hover-and-square check (added 2026-12-09) |
| `tools/score_route.py` | Phase 10A step 5: the route score (not written yet) |

Large files (models, logs, videos) stay out of git, like the render data.

## Phase 0. Install (done 2026-12-03)
- WSL, PX4 v1.18.0 source, `ubuntu.sh --no-nuttx`, Gazebo Harmonic 8.15.0, a WSL restart, and the first build (`make px4_sitl_default`, 146 s).
- **Done when:** the build finishes and `build/px4_sitl_default/bin/px4` exists. Passed.

## Phase 1. First flight in Gazebo (passed 2026-12-03)
**Result:** all eight steps ran; the commands and numbers are in `docs/SIM_SETUP.md`. What phase 1 found that later phases depend on:
- Gazebo drew on the CPU until `GALLIUM_DRIVER=d3d12` was set; with it, the RTX 5060 Ti, and the simulation kept real time (factor 0.9999) with the window open.
- PX4 v1.18.0 will not arm without a ground-station link (`NAV_DLL_ACT` = 2 by default). Phase 1 set it to 0 for the test only; from phase 2 the ground station or the node supplies the link.
- A second Gazebo window open on the PC captured PX4's connection; `GZ_PARTITION=px4sim` keeps them apart. `run_sim.sh` (phase 3) sets all three variables.
- Camera: `/world/<world>/model/x500_mono_cam_0/link/camera_link/sensor/camera/image`, 1280 x 960 RGB, 99.7° horizontal field of view, focal length 540 px, 30 Hz set in the model.
- PX4's lawn world is an empty flat plane, so phase 3's world adds everything on it.

The steps as planned:
1. Restart WSL once after the installer (`wsl --shutdown` in Windows). Done 2026-12-03.
2. In an Ubuntu terminal: `cd ~/PX4-Autopilot && make px4_sitl gz_x500`. A Gazebo window should open on the Windows desktop with the quad on a grey plane.
3. In the PX4 shell (`pxh>`): `commander takeoff`, wait for the hover, then `commander land`.
4. Check the graphics card Gazebo used: the Gazebo window's frame rate, and `nvidia-smi` in Windows showing the Gazebo process. (Settled later: Gazebo draws on the AMD RX 6700 XT, set by `run_sim.sh`; the NVIDIA card is kept for rendering and training. `~/.gz/rendering/ogre2.log` names the card on its `GL_RENDERER` line.)
5. Without a window, for scripted runs: `HEADLESS=1 make px4_sitl gz_x500`.
6. Repeat with the camera model, `make px4_sitl gz_x500_mono_cam`, and in another terminal `gz topic -l | grep image`, then `gz topic -e -t <image topic> -n 1 | head` to see a frame arrive. Record the topic name and the camera's resolution and field of view (from the model's SDF in `Tools/simulation/gz/models/x500_mono_cam/`).
7. Try a stock world: `PX4_GZ_WORLD=lawn make px4_sitl gz_x500_mono_cam`.
8. Find the flight log under `build/px4_sitl_default/rootfs/log/` (a `.ulg` file per flight).
- **Done when:** takeoff, hover and landing work in Gazebo; the camera topic name is recorded; one `.ulg` file exists. Copy the working commands into `docs/SIM_SETUP.md`.

## Phase 2. Ground station, logs and networking (passed 2026-12-03 except the joystick)
**Result:** QGroundControl v5.1.5 on Windows (checksum matched the official release) armed, took off, held and landed the simulated quad; a log was read and plotted. Details in `docs/SIM_SETUP.md`. What changed from the steps below:
- No link set up in QGroundControl and no WSL networking change: PX4 sends to the Windows side of WSL's network (`mavlink start ... -t <WSL gateway> -o 14550`), where QGroundControl already listens. The address is looked up at each start, so restarts don't matter. Mirrored networking stays optional; revisit it in phase 8 if the Pi needs it.
- QGroundControl counts as the ground-station link, so `NAV_DLL_ACT` keeps its default.
- Position and Altitude modes were refused with no joystick connected; that waits for the Pocket's cells.
- `tools/ulog_plot.py` (pyulog and matplotlib, already installed) replaced PlotJuggler for the log check; PlotJuggler is optional.

The steps as planned:
1. **QGroundControl.** Two ways; choose one:
   - On Windows (the installer from the official QGroundControl site; downloading it needs your OK). In QGroundControl: Application Settings > Comm Links > add UDP, server = the WSL address (`hostname -I` in Ubuntu), port 18570. The address changes after each WSL restart.
   - Inside WSL as a Linux app window (the official AppImage). It finds SITL on its own, but the RadioMaster Pocket joystick is easier to use from Windows.
2. **WSL networking.** Leave the default (re-enter the address after restarts) or switch to mirrored networking, one line (`networkingMode=mirrored`) in `%UserProfile%\.wslconfig`, after which Windows and WSL share `localhost`. Mirrored also makes Phase 8 (Pi in the loop) simpler. It is a Windows setting, so it's your call; recommended.
3. **PlotJuggler** for `.ulg` logs: open a log from Phase 1 and plot altitude and the vertical velocity setpoint.
4. **Joystick:** the owner has the Pocket's 18650 cells (2026-12-03); plug it in by USB as a joystick and calibrate it in QGroundControl (Vehicle Setup > Joystick). Practice takeoff, hover, landing, Position and Altitude modes; aim for 3 hours before the first real flight (Stage 1).
- **Done when:** QGroundControl shows the simulated quad, can change modes and arm; a log opens in PlotJuggler.

## Phase 3. The project world and simulation parameters (passed 2026-12-03)
**Result:** `bash sim/gazebo/run_sim.sh` starts Gazebo with `shirt_lawn`, both figures walking, and PX4 with the camera quad, the simulation parameters and the QGroundControl link; it ran at real time. All eight parameters read back as set. Details in `docs/SIM_SETUP.md`. What changed from the steps below or was found:
- `sim/gazebo/make_world.py` generates the world and the figure models from the Fuel download. Obstacles are plain boxes, not Fuel models. The hiding figure (a third actor) is not added yet; the target already passes behind a box.
- Gazebo does not publish actor positions, so the figures' truth comes from their scripted paths (`tools/actor_truth.py`), checked against the camera image to within 1-3 px. Waypoints are written every 0.25 m because Gazebo smooths motion between sparse waypoints.
- PX4's launcher can't be pointed at the project's worlds folder, so `run_sim.sh` starts Gazebo itself and PX4 attaches (`PX4_GZ_STANDALONE=1`).
- The figure's jeans are dark blue, so the colour check must sample the torso. A propeller blade of the stock x500 shows in the top right of the camera frame.

The steps as planned:
1. **World** `sim/gazebo/worlds/shirt_lawn.sdf`, built from PX4's `lawn.sdf` (or `default.sdf` if the lawn's frame rate is poor) plus:
   - two walking figures ("actors") on scripted paths: a target walking an 8-10 m arc around the take-off point, and a second figure that crosses between the target and the drone; later a third that hides behind an object;
   - a few obstacles to hide behind (boxes or trees from Gazebo Fuel).
   The standard walking figure is a Gazebo Fuel model (`walk.dae`, from the Gazebo actor tutorial). Gazebo downloads Fuel models on first use; that download needs your OK.
2. **A blue top for the target:** copy the walking figure into `sim/gazebo/models/` and recolour its shirt texture royal blue (about hue 222). This gives the colour check something to lock on to. It is not a model of your shirt: Gazebo actors use COLLADA files, which Blender 5.3 no longer exports. Blender 4.2 (also installed) still exports COLLADA; trying an MPFB person from it is optional and untested.
3. **Parameters** `sim/gazebo/params/sitl.params`, loaded at start. Names to confirm in v1.18.0 with `param show <name>` before relying on them:
   - offboard loss: `COM_OF_LOSS_T` (seconds before PX4 declares offboard lost) and `COM_OBL_RC_ACT` (what it does then);
   - no radio in simulation: an exception so offboard flight is allowed without RC (`COM_RCL_EXCEPT`), only in the simulation file;
   - geofence: `GF_MAX_HOR_DIST` 40 m, `GF_MAX_VER_DIST` 20 m, `GF_ACTION` Return;
   - speed limits as a second layer behind the node's own caps (`MPC_XY_VEL_MAX`, `MPC_YAWRAUTO_MAX`).
4. **Start script** `sim/gazebo/run_sim.sh`: sets the world search path so PX4 finds the project world (PX4 reads `PX4_GZ_WORLD` and `PX4_GZ_WORLDS`; `PX4_GZ_STANDALONE` lets Gazebo be started separately), loads the parameter file, starts `gz_x500_mono_cam`, with an option for `HEADLESS=1`. It also sets the three variables from phase 1 (`GALLIUM_DRIVER`, `MESA_D3D12_DEFAULT_ADAPTER_NAME`, `GZ_PARTITION`) and starts the MAVLink link to QGroundControl from phase 2.
5. **Ground truth:** list the pose topics (`gz topic -l | grep pose`) and confirm the actors' and the drone's positions can be read while it runs.
- **Done when:** one command starts the drone in the project world with both figures walking; actor and drone positions can be read; the parameters show the set values.

## Phase 4. C++ node skeleton and offboard safety, no vision (passed 2026-12-03)
**Result:** MAVSDK v4.3.0 (checksum matched) unpacked into `~/opt/mavsdk` without sudo; `node/` builds cleanly; 18 unit tests (455 checks) pass; the node flew SITL with a scripted sweep target; 10 of 10 kill tests ended in Hold. Details in `docs/SIM_SETUP.md`. What changed or was found:
- **MAVSDK re-sends the last setpoint by itself,** so "stop sending setpoints" needs the Offboard plugin stopped or destroyed. The node now asks PX4 for Hold after 3 s lost (or goes quiet with `on_lost_stop = silent`), and goes quiet with no mode request when the pilot leaves Offboard or the link drops. All three paths were checked in SITL.
- No unit-test library is installed (no sudo), so the tests use a small built-in harness; CTest runs them.
- The state machine adds a `lost` state (the first 0.5 s: the last command fades to zero) before `holding`; `stopped` is final for the run.
- Cutting the network path was not tested (needs sudo for firewall rules); a frozen node (SIGSTOP) stands in. QGroundControl's display of the events was not checked.
- Velocity-only setpoints let the hover height creep down a few centimetres per session; phase 5 should hold height.

The steps as planned:
1. **Install MAVSDK** in WSL: the release package for Ubuntu 24.04 from the MAVSDK GitHub releases (download needs your OK) or a build from source. Run its offboard example against SITL first.
2. **Create `node/`** (CMake, C++17): MAVSDK, OpenCV (from Ubuntu packages), a unit-test framework.
   - `link/`: MAVSDK connection from the config file; heartbeat and flight-mode monitoring.
   - `control/`: yaw rate from horizontal pixel error; forward speed from box-height error; deadband; low-pass filter; caps of 1.5 m/s and 30°/s.
   - `safety/`: a state machine (idle, tracking, lost, holding, stopped); target lost 0.5 s: zero velocity; lost 3 s: stop sending setpoints so PX4's offboard-loss failsafe takes over; setpoints at 10-20 Hz (PX4 needs at least 2 Hz).
   - `log/`: a CSV per run with the columns below.
3. **Unit tests:** controller maths (signs, caps, deadband), the lost-target timers, the state machine.
4. **Kill tests in SITL:** start offboard, then kill the node (Ctrl-C and `kill -9`), unplug its network path, stall its loop. Each must end with PX4 holding or landing, as configured.
- **Done when:** unit tests pass; ten kill tests in a row end safely; QGroundControl shows the offboard-loss event each time.

## Phase 5. Scripted target, controller only (2026-12-03)
**Result:** see `docs/SIM_SETUP.md` (phase 5). What was built or found:
- `tools/truth_bridge.py` projects the target's true position into the camera with the drone's real attitude and sends it to the node over UDP; checked against camera frames within a few pixels, on the ground and in flight. The node gained a `udp` target source (stale after 0.3 s) and height hold.
- First set of 10 runs (yaw gain 40, filter 0.3 s): 9 of 10, the failure 0.45 s after Offboard started. Gain 50 and filter 0.2 s for the next sets.
- **Third set (gain 50, headless): 10 of 10** with the window starting when the target is first within 0.25 of centre (lock-on within 1.8 s; mean offset 0.15, 95th percentile 0.175, no losses); 9 of 10 if the window starts at the first sample inside 0.4, the failure 0.3 s after Offboard while PX4's yaw rate built up (`MPC_YAWRAUTO_ACC` 20°/s²). The 0.25 lock-on rule is proposed, for the owner to accept.
- **The Gazebo window leaks memory:** 26.9 GB after 40 minutes with the walking figures and the camera, which starved PX4 and broke the second set. Cause: WSL's D3D12 graphics driver (gz-sim #2873); the server now draws in software and stays flat, the window is for watching only.
- Faults (hidden 0.5, 2, 5 s; noise; jump) all ended safely. The first hiding box hid the target 4.2 s per lap, so it was moved to hide it about 1.8 s, twice per lap, for the phase 6 hiding test.
- **Tracking on and off in flight** (node `standby = true`): the pilot's Offboard switch engages tracking, any other mode hands back, as often as wanted. Simulation test 15 of 15 checks, three engagements each back within 0.25 of centre in 2.4 s or less and then all tracked samples inside 0.4. Default off; kill tests 6 of 6 after the change.

The steps as planned:
1. Read the target's true position (from its script, `tools/actor_truth.py`, since Gazebo does not publish actor poses) and the drone's pose (from Gazebo's pose topic or PX4), and project the target into camera pixels with the camera's field of view and mounting angle (from Phase 1).
2. Feed those pixels to the controller as if they came from a detector. This tests control alone.
3. Tune the deadband and filter. Plot pixel error over time.
4. Add measured faults: hide the target (stop publishing for 0.5 s, 2 s, 5 s), jump it, add noise to its position.
- **Done when:** the target stays in the central 40% of the frame for 2 minutes while walking the 8-10 m arc, in 10 runs in a row; every fault ends in a hover or a landing.

## Phase 6. Camera and detector in the loop (passed 2026-12-05)
**Result:** see `docs/SIM_SETUP.md` (phase 6). Built in `node/src/vision/` with the `shirt_turns` world (the target turns its back 11 s twice a lap). The stock YOLO11n finds Gazebo's figures (93-99% of frames), so ground-truth boxes were not needed. Colour identity, 10 two-minute runs: 10 of 10, worst offset 0.25, no switch to the crosser in 106 crossings (6 brief tracker swaps were caught by the colour check within about half a second). Truth identity: 12 of 12 back views held. Hiding box: 41 of 41 re-found within 3 s. Out of view and node kills: all ended in a hover. Lock-on rule for scoring: the window opens when the target is first within 0.25 of centre (as proposed in phase 5) and again after any gap of 1 s or more. Parameter changes from the plan below: evidence kept within ±8 (`evidence_cap`); the tracker never extrapolates box size, weights overlap by height similarity, and lets a recently lost track take back weak boxes.

The steps as planned:
1. **Frame source interface** with three versions: Gazebo topic (this phase), network stream (Phase 8), Pi camera (the real drone). The detector and controller code never changes between them.
2. **Gazebo frames** in C++ through Gazebo's transport library (installed with Gazebo), converted to OpenCV images.
3. **Detector:** export `sources/downloads/yolo/yolo11n.pt` to NCNN at 320 and 416 px with Ultralytics on Windows; build NCNN in WSL; run it in the node. First check by eye and by score whether the detector finds the Gazebo figures at all at 5-15 m. If it misses them, note it and use ground-truth boxes for the lock tests rather than tuning the detector to Gazebo.
4. **Tracker:** ByteTrack-style matching (box overlap plus a Kalman filter on the box), written in the node.
5. **Identity check, three switchable modes.** Every mode gives each person three scores per frame, target / not target / can't tell (the labelling rule in `docs/DATA_QUALITY_SPEC.md`, point 8), so the lock logic never changes:
   - `truth`: from Gazebo's actor names and each actor's heading to the camera: the target facing the camera (within 60 degrees) gives "target", facing away gives "can't tell", the other figures facing the camera give "not target" and facing away "can't tell". Optional noise and misses. This tests the lock and memory rules alone;
   - `colour`: hue sampled from the torso at lock-on, as in the tracking design (a match counts as weak evidence only: the plain blue look-alike matches too);
   - `classifier`: the shirt classifier exported to NCNN. Only a smoke test here (does it run, how fast): Gazebo figures are not your shirt, and the current classifier is the flawed two-class version 1.
6. **Lock and remember (decided 2026-12-04; parameter values are starting points to tune).** The tracker keeps *who* (track numbers from box overlap and the Kalman filter's predicted position); a per-track evidence score keeps *how sure*:
   - **Score:** each track starts at 0. Each frame with an identity result: `E = E * d + (1 - p_cant) * clip(ln(p_target / p_not), -3, +3)`, where `d = 0.5^(dt / 20 s)` fades the score toward neutral with a 20 s half-life, and the clip stops one frame from deciding alone. "Can't tell" frames leave the score almost unchanged.
   - **Lock on:** when not locked, lock on to a track once its score reaches +4 (several confident "target" frames) and no other track is above +2. Otherwise keep looking or hold.
   - **Keep the lock:** while the locked track is alive, follow it whatever its score, including long stretches of "can't tell" (the target walking away with the plain back toward the drone). Drop the lock only if the score falls to -3 (repeated clear "not target": a print-bearing area in view without the print) or the track is lost.
   - **Gaps:** the tracker keeps a lost track for up to `lost_stop_s` and takes it back, with its score, if a new box appears where the Kalman filter predicts it within that time. After that, re-lock only by the lock-on rule (fresh tracks start at 0, so a stranger needs fresh evidence). The coast (0.5 s), hover (to 3 s) and hand-back rules stay as they are.
   - **Log:** every track's score and the lock state each frame, so turnarounds, crossings and drops can be replayed and the parameters tuned.
7. **Score against Gazebo's truth:** box error, wrong switches, time to lock and to re-lock, time held through "can't tell", using the crossing and hiding figures.
- **Done when:** 10 runs in a row keep the target centred for 2 minutes with the detector, tracker and `colour` identity in the loop; in `truth` mode the lock holds through 10 turnarounds of at least 10 s facing away, and the crossing figure causes no switch in 10 crossings, including crossings while the target faces away; a figure facing the camera with no print never gets the lock; every injected fault (hide, out of view, kill the node) ends in a hover or a landing.
- Detector timing here is on the PC and is not an on-board figure.

## Phase 7. Pi 4 speed, then Pi speed in the simulation (passed 2026-12-06)
**Result:** the benchmark passed on 2026-12-04 (`docs/SIM_SETUP.md`, phase 7). Step 4, the Phase 6 test at the Pi's speed (about 9.7 frames a second, each result 100 ms after its frame): the float YOLO11n at 320 px passed 5 of 5 flights; the INT8 model failed (2 of 10, then 1 of 5 at full speed, then 0 of 5 with lower thresholds): beside the hiding box it gave no box on a visible target. The float model is the detector for now (8.63 frames a second on the Pi against 9.69 for INT8). Details and the offline comparison tools are in `docs/SIM_SETUP.md`, "Phase 7 step 4".

The steps as planned:
1. **Set up the Pi 4:** Raspberry Pi OS Lite 64-bit (setup steps below); check its RAM.
2. **Benchmark:** YOLO11n and YOLOv8n exported to NCNN at 320 and 416 px, on phone video of a person walking, filmed from a height. Log 1,000+ frames after warm-up: FPS, median and 95th-percentile latency, CPU temperature, `vcgencmd get_throttled`. Record the cooling fitted.
3. **Gate:** at least 5 FPS, 250 ms median and 400 ms 95th percentile at 320 px. Pass: Camera Module 3. Fail: the AI Camera.
4. **Put the Pi's numbers into the simulation:** in the node, add a delay equal to the measured latency and drop frames to the measured rate. Repeat the Phase 6 test.
- **Done when:** the Pi numbers are recorded and the Phase 6 test passes at Pi speed (or the failure is understood and the AI Camera route chosen).

## Phase 8. Pi in the loop (passed 2026-12-06)
**Result:** 10 of 10 two-minute flights with the node and the float detector on the Pi, Gazebo and PX4 on the PC, frames sent over the cable as raw I420 by `frame_sender`, MAVLink from PX4 to the Pi over a second link (`run_sim.sh --pi-host`), 3 detector threads and a 15 fps feed: no switch to the crossing figure (the lock stayed on the same track through 96 of 102 crossings), 169 of 169 gaps re-found within 3 s, latency from frame arrival to command 234-251 ms median (314-341 ms 95th percentile), the Pi at about 7.7 frames a second. The frame feed costs the Pi about 10% of its detector speed against the bench; a real camera should cost less (to be measured). Details in `docs/SIM_SETUP.md`, "Phase 8".

The steps as planned:
1. The node and the detector run **on the Pi**; Gazebo and PX4 stay on the PC.
2. The PC sends Gazebo camera frames to the Pi over Ethernet (JPEG over UDP or TCP, a small sender in `node/`); the Pi sends MAVLink back to PX4.
3. Networking: with mirrored WSL networking the Pi reaches PX4 at the PC's address; with the default, add a PX4 MAVLink stream aimed at the Pi's address (`mavlink start` in the PX4 shell; check the flags in the PX4 docs).
4. Measure the network's share of latency.
- **Done when:** the Phase 6 test passes with the Pi doing all the thinking.

## Phase 8A. Start-up fix and slow follow (passed 2026-12-08)
Added 2026-12-08 for Stage 5 of STAGED_PLAN, which until then had no simulation. **Result:** see `docs/SIM_SETUP.md`, "Start-up fix and slow follow". At the Pi's speed (about 7.7 frames a second, about 230 ms from frame to command, imitated on the PC):
- **Start-up:** with the target 0.3 or more off centre at engagement, the yaw loop no longer overshoots: median overshoot 0.00 and worst 0.21 in 7 starts, against 0.18 and 0.40 (one past the 0.4 limit) in 8 starts before; settled within 0.1 of centre in 7 of 7 starts, median 2.4 s, against 7 of 8, median 7.0 s.
- **Slow follow, `shirt_follow` world:** 5 of 5 three-minute follows passed: 128-131 m flown each, target distance median 9.7 m (6.1-12.8 m, 97-98% of frames within 6-12 m), range estimate within 0.09-0.11 m of the truth (median), no switch to another figure, every gap re-found within 3 s, worst offset 0.25-0.28.

What was built:
1. **Turn correction** (`turn_correction`): the yaw loop uses where the target is now, after the turn the drone made since the frame was taken (heading from PX4's telemetry, kept in `control/pose_history`).
2. **Range from the box** (`control/target_geometry`): the ground-plane range from the box's bottom edge, the camera's height and the drone's pitch, checked against the range from the box height; when they disagree (part of the person hidden) the frame gives no range.
3. **Follow controller** (`control/follow`, `forward_mode = range`): the target's ground position from range and bearing, its velocity from a 1.5 s fit, forward speed = its speed along the view + 0.4 m/s per metre of distance error (0.5 m deadband), 9 m standoff, 1.5 m/s forward and 0.5 m/s back, forward only while the target is within 0.2-0.6 of centre, forward acceleration limited to 0.5 m/s².
4. **Camera-motion compensation in the tracker** (`motion_comp`): tracks are moved by the camera's own turn and tilt since the last frame before matching.
5. **Range-jump check:** a position no walking person could reach from the last ones is left out of the follow, and the lock is told to doubt the track.
6. **Test setup:** the `shirt_follow` world (`make_world.py`), `node/tests/follow_test.sh`, `tools/score_follow.py`, `node/tests/startup_test.sh`, `tools/score_startup.py`; the simulation geofence widened to Stage 5's 60 m.
- **Done when:** large-offset start-ups do not cross 0.4 on the far side; 5 three-minute follows in a row at the Pi's speed each fly 50 m or more, keep the target within 6-12 m for 90% of frames and never nearer than 4 m, keep it within 0.4 of centre after lock-on, and never switch to another figure. Passed.
- With these changes the phase 6 test passed again, 10 of 10 (2026-12-08), with Gazebo drawing on the graphics card: software drawing runs at only 0.69-0.79 of real time with the camera and figures, too slow for timed tests.
- Not covered here: wind, a target that runs, uneven ground (the ground-plane range assumes flat ground), and the real camera's distortion and mounting angle.

## Phase 8B. The simulator in step with the real drone, and the close follow
Phases 1 to 8A passed with PX4's own camera, a stand-in for the identity check and a 9 m follow. The work that makes the simulator measure what the real drone will do, and takes the follow to the owner's close distance, is not listed in this file: its order is `wiki/projects/drone/plan/work-order.md`, each step is a problem page with its fix and done-when (`wiki/projects/drone/problems/`, ids S and F), and what has been flown is in the round pages (`wiki/projects/drone/rounds/`). Commands: [SIM_SETUP.md](SIM_SETUP.md), "One camera, one height, one follow distance".

## Phase 9. Real Pixhawk on the bench, props off (after Order A in the build checklist arrives)
1. Flash PX4 v1.18.0 on the Pixhawk 6C Mini from QGroundControl.
   - **2026-12-08: done.** The Pixhawk was on v1.16.0; QGroundControl flashed its stable release, and the board reports PX4 1.18.0 at the commit of the `v1.18.0` tag the simulation is built from. All 95 changed parameters carried over unchanged. The props-off checks (motor order, radio, kill switch) are to be repeated before any flight.
2. Same node, same Pi; only the config changes, from UDP to the Pi's serial port wired to TELEM2.
   - **2026-12-08: config written, no serial link yet.** `node/config/bench.conf`; the node on the Pi opens the port with it at 921600 and finds no autopilot, because the Pi is not wired to TELEM2 (no lead in hand; 0 bytes in both directions). **Meanwhile, through the PC:** with `tools/mav_relay.py` passing the Pixhawk's USB link to the Pi over Ethernet, the same node connected to the real Pixhawk in 1 s and waited for Offboard (`docs/SIM_SETUP.md`, phase 9). The serial link itself is still to be tested.
3. PX4: a MAVLink instance on TELEM2 in Onboard mode at the node's baud rate (check the PX4 Raspberry Pi companion page for current parameter names). Load the failsafe parameters tested in simulation, minus the simulation-only radio exception.
   - **2026-12-08: done** (set on v1.16.0, read back the same on v1.18.0). `MAV_1_CONFIG` 102, Onboard, 921600; `COM_OBL_RC_ACT` 5, fence 40 m out and 20 m up, `MPC_XY_VEL_MAX` 3 m/s, `MPC_YAWRAUTO_MAX` 45 (v1.18's default is 60). Left as they were: `GF_ACTION` (Hold; with Return PX4 refuses to arm without a valid home), `NAV_DLL_ACT` (0) and the radio exception (0). Values before and after: [SIM_SETUP.md](SIM_SETUP.md), phase 9.
4. Kill the node with props off: PX4 must report offboard loss and do what it is set to.
   - **2026-12-08: passed once, over the PC relay instead of the serial link.** Props off, battery on, armed in Offboard with the node streaming; the node killed with SIGKILL; PX4 reported the failsafe 1.06 s later and switched to Hold. Indoors this needed five GPS limits and the 10 s auto-disarm raised for the test; all were put back. Repeating it over the serial link is left for when the lead arrives (`docs/SIM_SETUP.md`, phase 9).
- This is Stage 2 of STAGED_PLAN. Real flying starts at Stage 3.

## Phases 10 to 16: simulations for the hide-and-seek checkpoints

Added 2026-12-08. These build the simulations for checkpoints 2 to 7 of [STAGED_PLAN.md](STAGED_PLAN.md). Nothing here is built yet except steps 1 to 3 of phase 10A for two scenes (2026-12-08). The aim is to copy the real house and forest areas as closely as this PC allows, so that each real flight has already been flown here. Findings behind the choices: `wiki/references/drone-forest-simulation-and-gps.md`.

**How the two tools are used together**
- **One site file, two builders.** A local file `sources/downloads/boundaries/site.json` (not in git: it locates the building) holds the launch point, both KML polygons in local metres, and every surveyed tree (position, trunk width, height of the lowest branch, kind). `make_world.py` builds the Gazebo world from it and a Blender builder makes the same forest from it. The drone then flies in Gazebo through the same trees the renders show.
- **Building beats importing.** Whole Blender scenes do not move into Gazebo: their grass and leaves are generated inside Blender (one scene hands the renderer 6.1 million grass objects), their materials are node set-ups Gazebo cannot read, and their lighting stays behind. Single objects do move: a tree, a trunk or the building exported from Blender as an OBJ mesh with its colours baked into image textures (reported to work with Blender 5 and Gazebo Harmonic; Blender 5.3 has no COLLADA export, Blender 4.2 on this PC still has). Collisions are plain cylinders and boxes, never the detailed mesh.
- **Layout before looks (owner, 2026-12-08).** In Gazebo the shapes, places and sizes of things matter more than how they look: the drone has to be guided through a place and tested there. So the copies in phase 10A are built from plain shapes first, and the tree and ground looks (phase 10, step 3) come after the copies fly.
- **Gazebo flies it; Blender shows it.** Gazebo's camera images stay too plain to train or judge perception. Any Gazebo flight can be rendered again in Blender: log the drone's and figures' positions for every frame, play them back in the Blender copy of the site, and render the camera's view with exact truth. That gives realistic video of a flight the node actually flew.
- **Real measurements replace defaults** as they arrive: the surveyed trees, the weighed QAV250 and its hover throttle, the AI Camera's lens calibration, the logged GPS error under the trees, the logged height wander, and the Pi's measured delay (already in, phases 7 and 8).

**Already on this PC, unused so far (checked 2026-12-08 in the PX4 v1.18.0 source)**
- Worlds: `forest.sdf` (pine trees from Gazebo Fuel, a download that needs the owner's OK) and `windy.sdf`.
- Drones: `x500_depth` (a 640 x 480 depth camera reaching 0.2 to 19.1 m, for scoring only) and `x500_vision` (for position fed from outside).
- GPS faults: with `SYS_FAILURE_EN` set, `failure gps off`, `stuck` and `wrong` act on the simulated GPS; `SIM_GPS_USED` sets the satellite count reported.
- The simulated GPS error is fixed in the source: a slow wander of 0.8 m amplitude, with reported accuracy 0.9 m sideways and 1.78 m in height. It cannot be turned up from a parameter, so worse GPS under trees needs a small local change to PX4's Gazebo bridge.

### Phase 10. The site model and the realism inputs (shared by every later phase)
1. **KML reader** (`tools/kml_site.py`): polygons to local metres about the launch point, written to `site.json`, with a set-in route and a PX4 geofence file. Check it by loading the geofence in QGroundControl over the satellite map.
   - **2026-12-09: done.** `tools/kml_site.py` writes `site.json`, a patrol route and two geofence plans into the git-ignored `sources/downloads/boundaries/`. Loading the geofence over QGroundControl's satellite map is the owner's check, not done.
2. **World from the site file:** extend `make_world.py` to set the world's origin to the launch point, draw both polygons on the ground, and place a block for the building (footprint and roof height measured by tape) and trunks from the tree list. A second mode fills a polygon with random trunks to a given spacing, for runs before the survey and for variety after it.
   - **2026-12-09: done, house block a placeholder.** `make_world.py --site` (worlds git-ignored as `sim/gazebo/worlds/site_*`), with `--fill` for random trunks. PX4 flew the patrol lap at 5 m and landed; real-time factor 1.006; both geofence plans uploaded and read back unchanged; flying across a fence was not tried.
3. **Tree and ground looks:** export two or three tree shapes and a bare-branch winter tree from the Blender tree scenes as OBJ with baked textures; ground texture from Poly Haven. Count frames per second with 50, 100 and 200 trees; keep the server drawing in software if the card path still crashes this PC.
   - **2026-12-09: built, one copy short of real time.** Four textured tree models exported from the Blender scenes (birch, oak, bare-branch winter oak, pine; git-ignored under `sim/gazebo/models/`); 50, 100 and 200 of them held 1.000 of real time at 30 fps on the card. `make_world.py --look textured` (default off) gives all four copies textured trees and ground with the plain collision shapes kept. Server-only speed: Grass and trees 1.006, Pine Ridge 0.974, City 1.001, Winter Forest 0.677 (390 bare oaks; next: fewer textured trees or no tree shadows). No PX4 flight in a textured copy yet. Stills: `docs/sim-reference/*-plain-vs-textured.jpg`; details in [SIM_SETUP.md](SIM_SETUP.md).
4. **QAV250 model** in place of the stock 500 mm drone, as planned in `wiki/references/drone-gazebo-vehicle-models.md`: weight, motor spacing and hover throttle from the real aircraft.
   - **2026-12-09: built with estimated inputs; refit when the drone is weighed and the first real hover throttle is logged.** `sim/gazebo/models/qav250/` and `sim/gazebo/params/qav250.params`, chosen with `run_sim.sh --model qav250` (the x500 stays the default; the shared PX4 tree is unchanged). Estimates: 0.73 kg, 250 mm diagonal, 4.5 N per rotor at 1860 rad/s, rate gains from PX4's HolyBro QAV250 airframe. In the Grass and trees copy it hovered at 0.598 throttle (PX4's estimate; the x500 shows 0.740) and held position within 0.04 m over 30 s; values, commands and results in [SIM_SETUP.md](SIM_SETUP.md), "Phase 10 step 4".
5. **Camera match:** set Gazebo's and Blender's camera to the AI Camera's measured field of view, resolution and mounting tilt (a checkerboard calibration once it arrives).
6. **GPS error switch:** a local change to PX4's Gazebo bridge so error size, reported accuracy and satellite count can be set while flying, by zone (open, forest edge, under trees) and from a recorded trace. First values come from published forest figures, then from the carried-walk log of checkpoint 4.
   - **2026-12-09: built and flown in the simulator.** A patch to PX4's Gazebo bridge (`sim/gazebo/px4_patches/`, built in a separate copy `~/PX4-gpsnoise` so the shared PX4 is untouched) adds `SIM_GPS_ZONE`: stock (unchanged), open, forest edge, under trees, custom, a zone map by position, and a recorded trace, all switchable in flight. Measured: stock 0.025 m rms (it reports 0.9 m), open 1.74 m, under trees 5.45 m rms (worst 10.5 m). Not yet: values from checkpoint 4's carried-walk log, and the tracking and route tests flown under the forest presets.
7. **The shirt in Gazebo:** export one MPFB person in the measured shirt through Blender 4.2 as COLLADA and try it as a Gazebo figure, standing and walking (untested; the fallback is today's recoloured figure with the colour check).
   - **2026-12-09: figures built and seen in Gazebo; pose fault open, no closed-loop runs yet.** `sim/gazebo/export_shirt_person.py` exports the shirt wearer and three others in the renders' roles (red top, the shirt's cloth without print, plain blue short sleeves) as COLLADA figures with a walk and an idle; `make_world.py --people mpfb` (or `mpfb_lookalike`, `mpfb_blue`) puts them in the figures worlds (`scene_grass_trees_figures_mpfb`, `..._mpfb_lookalike`). They stand on the ground, walk in step and the print shows; real-time factor 0.999. Open: Blender 4.2's COLLADA export drops the animation of 22 of 39 bones, so the walking figures lean forward about 33 degrees; then the phase 6 runs with colour and with the 128 px classifier. Details and next step in [SIM_SETUP.md](SIM_SETUP.md), "Phase 10 step 7".
   - **2026-12-09 evening: lean fixed and the first closed-loop runs flown** (audit finding 79). The exporter now keeps bones whose pose does not change (`keep_flat_curves`), so all 39 joints match the keyed walk and the figures walk upright on their scripted paths. 60 closed-loop runs with the 128 px classifier and the Pi's detectors (`tools/chain_gazebo_leg.sh`): every Grass and trees run lost the lock at the target's first back view (called "not target"); results in [SIM_SETUP.md](SIM_SETUP.md), "The test chain's Gazebo leg".
8. **Flight to render:** a logger for per-frame drone and figure positions, and a mode of `env_video.py` that plays a logged flight back in the Blender site copy.
   - **2026-12-09: built and run on the Grass and trees copy** (phase 10A step 7). `tools/flight_log.py`, `env_video.py --flight`, `tools/flight_score.py`; the site copy in Blender does not exist yet.
   - **2026-12-09, owner's decision: no further Blender playback.** Gazebo flights, and replaying Gazebo recordings through `vision_replay`, are what tune the logic; detection is judged on the video test set. The playback code stays but is not run further. Instead the people and the shirt are brought into Gazebo (step 7) and Gazebo runs use the models the Pi will run.
- **Done when:** one command starts PX4 in the site world with the right shapes and distances (checked against the KML); the geofence loads; a logged Gazebo flight comes back from Blender as a video with truth.

### Phase 10A. Gazebo copies of the Blender scenes (fly-through worlds)
Proposed 2026-12-08. Steps 1 to 3 are built and passed for Grass and trees and Pine Ridge (2026-12-08) and Winter Forest and City (2026-12-09; step 4); commands and figures in [SIM_SETUP.md](SIM_SETUP.md), phase 10A. Desert Highway, Grassland and Summer Garden are not built. Each Blender scene the renders use gets a Gazebo world with the same ground and the same solid things in the same places, as plain shapes, so the drone can be flown through the places the training images show. Steps 1 to 4 need nothing from phase 10 (no survey, camera or weighed aircraft) and can be done first. The builder made in step 2 is the one phase 10 step 2 uses for the site.

**What the scenes hold** (read-only count on 2026-12-08 with `sim/gazebo/scene_inventory.py`, at the density each file opens with; "large" means taller than 1.5 m or wider than 3 m; the area is the search box in `sim/shirt_render/env_scenes.py`):

| Scene | Area the renders use | Large solid things | Ground | What a copy needs |
|---|---|---|---|---|
| Grass and trees | 30 x 30 m | 25 placements drawn by `env_compose.py` with a fixed seed (22 in a ring 23-42 m out, 3 inside at 9-15 m; four tree models, about 10 m tall); 15 are planted, 14 in the ring and 1 inside, because the 10 draws of the skipped model plant nothing; each birch is a clump of three trunks (layout read 2026-12-08) | flat 56 m lawn | trunks and crowns; a plane |
| Pine Ridge | 33 x 41 m | 213 pines 5-19 m tall: 175 scattered on the terrain by geometry nodes (154 in the area the renders use), 38 standing off it (a row of 35 and the scatter's 3 template trees); about 1,000 grass clumps 0.2-1 m high (layout read 2026-12-08) | one mesh 35 x 43 m, 2.6 m of relief | trunks and crowns; a ground mesh |
| Winter Forest | 50 x 50 m | 589: about 170 thin trunks (0.4 m across, 4 m tall), about 400 bushes, mounds and rocks; two haze volumes to leave out | 106 m across, 12 m of relief | trunks, low boxes; a ground mesh |
| City | 145 x 110 m | 79 of 94 mesh objects: named buildings up to 25 m tall and 39 m across; lamp posts, flags and logs are each one merged object | base 172 m across | boxes per building; merged objects split into parts |
| Desert Highway | 54 x 56 m | one mesh of 956,004 faces spanning 298 m holds most of the scene | flat road | a scan, since there are no separate objects |
| Grassland | 90 x 90 m | none; the ground itself is made by geometry nodes | rolling; the renders accept ground from -5 to 11 m | a ground mesh only |
| Summer Garden | 40 x 65 m | about 5,000: 4,990 bushes about 1.6 m tall, about 25 trees 6-18 m tall, a fence of 2,963 pieces; one haze box to leave out | 147 m across | trunks, crowns, boxes; a ground mesh |

**How a copy is made**
- **One layout format.** `layout.json` per scene carries the same kinds of entry as the site file: a ground height grid, trunks (place, radius, height of the lowest branch, crown radius and top), boxes (centre, size, turn), a launch point, and a map of ground a person can stand on. `make_world.py` has one builder for both.
- **Ground from ray casts.** Down-casts on a 0.5 m grid over the search box plus 10 m, with the same ground objects and `surfaces_below` the renders use. Flat scenes get a plane; the others a ground mesh written from the grid.
- **Things from the evaluated scene.** Every evaluated instance is read, scattered ones included. A tree becomes a trunk cylinder (centre and radius from its vertices between 0.2 and 1.2 m, as `env_compose.trunk_xy` does), a lowest-branch height and a crown. Anything else becomes a box around each loose part.
- **A scan where objects are no help.** For merged meshes, ray casts in level slices every 0.5 m from 0.5 to 8 m above the ground mark the solid cells, and those are joined into boxes.
- **Err on the solid side.** A shape always encloses the real thing, so a path that is clear in Gazebo is clear in Blender.
- **Same coordinates.** Gazebo's origin is the scene's launch point, and the layout records the offset. A logged Gazebo position maps straight back into the Blender scene.
- **Generated, not in git.** Layouts, worlds and any mesh made from the downloaded scenes stay in ignored folders (`sim/environments/`, `sim/gazebo/models/`, `sim/gazebo/worlds/scene_*`); the scripts are in git, and one command rebuilds a copy.
- **As built (2026-12-08).** Trunks are read from the sampled mesh between 0.2 and 1.2 m, grouped into clusters: some trunks have almost no vertices there, and one object can hold several trunks. A crown is a stack of cylinders, one or more per height slice (0.5 m up to 6 m, 2 m above), so the space under the branches stays open; the single crown cylinder is kept in the layout too. The enclosing shapes pass the copy check as they are, so the collision shapes get no added margin. Each shape collides as a plain cylinder or box, and all shapes of a kind are drawn as one mesh. What was found on the way: `wiki/references/drone-gazebo-scene-copies.md`.

**Steps**
1. **Layout exporter** (`sim/gazebo/scene_layout.py`, run by Blender without a window; it saves nothing to the scene). Grass and trees first: flat ground and 25 placements.
   - **Done when:** the layout of Grass and trees lists every planted tree, and a top-down drawing of the layout laid over a top-down render of the scene shows each trunk within 0.2 m.
   - **Result (2026-12-08): met.** The layout lists all 15 planted trees (25 trunks: each birch is a clump of three; the other 10 of the 25 draws plant nothing). Rays across each trunk at 0.7 m put all 25 within 0.016 m of the layout, a sweep found no trunk the layout lacks, and the cut top-down picture shows each trunk cross-section inside its ring.
2. **World builder.** A layout mode in `make_world.py`: ground, trunk cylinders, crowns, boxes in flat colours, simple collision shapes, the walking figures optional. `run_sim.sh --world scene_<name>` starts it.
   - **Done when:** one command starts PX4 in the Grass and trees copy, the drone takes off and lands, and the real-time factor and camera rate are written down with the server drawing in software.
   - **Result (2026-12-08): met.** `run_sim.sh --world scene_grass_trees --headless --server-software` starts it (187 cylinders on a plane); the drone took off, held 5.00 m and landed and disarmed by itself. Server drawing in software: real-time factor 0.934 over a 40 s hover, camera 28.0 frames per real second (30.0 per simulated second).
3. **Copy check** (`tools/layout_check.py`). At 2,000 random points 0.5 to 6 m above the ground in the search box, Blender says by ray casts whether geometry is within 0.3 m, and the layout says whether the point is inside a shape.
   - **Done when:** at most 1% of the points are solid in Blender but free in the copy; the ground height differs by under 0.1 m at the median and never by more than 0.3 m; and the drone camera's view from the same five poses in both tools shows the shapes over the things they stand for.
   - **Result (2026-12-08): met for both scenes.** Grass and trees: 0 of 2,000 points (0.0%), ground 0.000 m. Pine Ridge: 7 of 2,000 (0.35%), ground 0.002 m at the median and 0.052 m at worst. In all five views of each scene every pixel where Blender shows a tree lies under a shape in Gazebo's frame (the script asks for 95%; the plan gave no number). Pine Ridge's grass clumps are left out of its world and show uncovered in three of its views.
4. **The other scenes, easiest first:** Pine Ridge, Winter Forest, City; then Desert Highway, Grassland and Summer Garden, which need the scan or a ground mesh with thousands of small things.
   - **Done when:** each copy passes step 3, and its shape count, real-time factor and camera rate are in `docs/SIM_SETUP.md`. A copy that cannot hold real time is thinned (bushes under drone height first) and the thinning is recorded.
   - **Pine Ridge (2026-12-08):** passes step 3; 1,267 cylinders and a ground mesh; PX4 took off, held 5.01 m and landed. Thinned once: its 999 grass boxes (all under 1 m) are left out, because physics alone ran at 0.93 to 0.96 of real time with them and 1.00 without. It still does not hold real time with the server drawing in software (0.505 in the hover, camera 15.2 frames per real second), and leaving out more shapes does not fix that (0.67 at best on the ground). The other five scenes are not started.
   - **Winter Forest and City (2026-12-09):** both pass step 3 on the graphics card at full speed. Winter Forest: 3,499 trunks all found (worst 0.048 m), ground worst 0.043 m, 0.85% of solid points free, views 95-100%; 2,333 collision shapes (low snow lumps merged into 1 m boxes, only shapes within 10 m of the search box collide); real-time factor 1.000, camera 30 fps. City: 2,042 boxes, 1,917 collision shapes; ground worst 0.134 m (raised stairs and kerbs, with a 0.25 m ground grid), 0.65% of solid points free, views 97-100%; real-time factor 0.999, camera 30 fps. City's first version (4,594 boxes from a 0.5 m scan) matched as well but ran at 0.62 of real time because of its box collisions, so the scan was coarsened to 1 m. Desert Highway, Grassland and Summer Garden are not built.
5. **Routes and a route follower.** A free-space map at flight height from the layout, with a margin round every shape, and a planner that writes `route.json` between chosen points. The node gets a route mode: position setpoints at a fixed height, facing along the route, with the same caps and hand-back rules (step 1 of phase 11, brought forward). `tools/score_route.py` reads the logged path against the layout: nearest approach to any shape, contacts, time taken.
   - **2026-12-09: passed on the PC.** `tools/plan_route.py`, the node's route mode (`source=route`, unit-tested), `tools/score_route.py`. Grass and trees: 10 of 10 at 3 m, no contact, closest 2.01 m, track error at most 0.54 m. Pine Ridge: 10 of 10 at 1.5 m, closest 2.32 m, track error at most 0.56 m, real-time factor 0.997 drawing on the card; with 1.5 m kept above and below there is no free height inside that forest, so its routes run along the edge. Not done: the Pi-in-the-loop half.
   - **Done when:** 10 of 10 flights of a route between the trees in two copies end with no contact and the nearest approach above the margin, on the PC and then with the Pi in the loop. The margin starts at 1.5 m (a choice) and is replaced by the measured track error.
6. **Figures in the copies.** The target and the crosser walk paths drawn on the standable-ground map, at ground height. The phase 6 test (yaw only) runs in each copy; slow follow runs there once forward motion is switched on for checkpoint 1.
   - **2026-12-09: met in Grass and trees; Pine Ridge only with true boxes.** Figure paths now fitted with a whole-body hiding rule (target hidden when trunks or crown shapes cover over half of its body box; truth bridge uses the same rule). Grass and trees, YOLO detector: 10 of 10 (worst offset 0.24-0.26, no switches, all gaps re-found within 3 s). Pine Ridge, true boxes: 10 of 10 (crossings 160 of 160, back views 39 of 39, longest gap 2.9 s), so the lock and yaw loop hold among trees. Pine Ridge with YOLO: 0 of 10 in every try: the stock detector misses the blue figure against the copy's dark trunks even in full view (found in 22% of frames at 100-160 px, 39% with lighter colours, against 99% on the lawn copy). Recorded as a property of the plain-shape copy; the plan does not tune perception on Gazebo frames. The light-colour run was on a heavily loaded PC (real-time factor 0.73) and needs a rerun for a fair pass or fail.
   - **Done when:** the phase 6 pass marks are met in two copies.
7. **Flight to render, on a copy first** (phase 10, step 8). A logged flight through a copy is played back in the original Blender scene with the shirt wearer on the figure's path, and the rendered frames are scored with the node's own vision code (`vision_replay`) and the shirt classifier.
   - **Done when:** one flight comes back as video with truth, the camera path never passes through Blender geometry, and the lock result on the rendered frames is recorded beside the Gazebo run's.
   - **2026-12-09: met for a 5.5 s window.** One Grass and trees flight logged; camera path at least 1.24 m from Blender geometry in all 1,187 frames; flight frames 86-168 rendered with truth, target placed within 3.2 px of the Gazebo figure. Node replay locked on the target 0.92 of visible frames on Blender against 0.93 on Gazebo, held every frame after first lock, no wrong locks; the shirt classifier pipeline 0.99 on Blender. The rest of the tracking window (crossings and back views) is not rendered. Figures in [SIM_SETUP.md](SIM_SETUP.md).

**What the copies cannot show:** leaves, twigs, grass, light and weather, and anything thinner than the shapes. Gazebo's frames stay plain, so the shirt classifier is not judged on them; step 7 is how a flown path gets realistic frames.

### Phase 11. Perimeter patrol (checkpoint 2)
1. Patrol state in the node, flown on the building route from `site.json`.
2. Runs: calm; with wind (`windy.sdf` settings moved into the site world); with the open-sky GPS error; with a satellite drop and a `failure gps off` mid-lap; pushed across the boundary to prove the geofence; low battery mid-lap with PX4's battery drain set short.
3. Measure the sideways and height error of the track against the route, and from them the set-in margin that keeps every lap inside the polygon and clear of the building block.
- **Done when:** 10 laps in a row stay inside the polygon and at least the margin from the building block; every fault ends in hold, return or land as set; the same passes with the Pi in the loop.
- **Blender:** none.

### Phase 12. Search and find in the open (checkpoint 3)
1. A figure that stands still at a place drawn at random each run (seeded, so a run can be repeated), with some places behind boxes; the green figure walks through as a decoy.
2. **Detection range first:** fly straight at a standing figure and record the distance at which the detector first holds it, at 320 and 416 px. That distance sets the spacing of the look-round points and the turn rate.
3. Search state machine in the node: route, look round, sighting, lock by the existing rule, lost, resume, return on time or battery.
4. Score over many seeded runs: found or not, time to find, share of the area seen, wrong locks.
- **Done when:** found in 9 of 10 runs inside the flight-time budget, no lock on the decoy in any run, with the Pi in the loop.
- **Blender:** a new data version for the search view (the wearer small and far, still, sitting or crouched, partly hidden, entering from the frame edge) and video test set 2 with sweep clips: the camera turns past a still target, and past look-alikes only. Each is a new pool under the pool rules; test clips stay test only.

### Phase 13. Forest readiness (checkpoint 4)
1. **The forest copy in Blender:** the surveyed trees from `site.json`, bark and ground from Poly Haven and the tree scenes' own materials, a Poly Haven sky turned to the sun's direction for the season and hour, bare branches for winter. It is built to be a plausible forest of that layout and season; it is not checked against or tuned to filmed footage (the owner's direction, 2026-12-08).
2. **Under-canopy data version:** camera at 2-3 m among the trees; each still also writes exact depth and trunk outlines. Train the trunk detector on it and score single-image depth against the exact depth, by distance and trunk width.
3. **Position from the camera:** score candidates two ways, cheapest first: on Gazebo flights with the simulated camera and motion sensors against the true path; on Blender fly-through clips with the exact camera path. Then time the best one on the Pi, and run it there during the carried walk of checkpoint 4, logging its position against the GPS track (numbers only, no video kept).
4. **GPS under trees in Gazebo:** fly the phase 11 and 12 runs with the under-tree zone switched on (worse error, fewer satellites, short dropouts), and record what PX4 and the node do at each level. This fixes, before any flight, the level at which the drone must hold or hand back.
- **Done when:** the trunk detector or single-image depth meets the checkpoint 4 gate on rendered clips; the GPS level that PX4 still flies on is known and written down; the camera-position candidate has a drift figure and a rate on the Pi.

### Phase 14. Follow among obstacles (checkpoint 5)
1. Worlds: random trunk fields at the surveyed spacing and at half of it, then the site world itself; PX4's stock `forest.sdf` as an outside check.
2. **Truth first, then the real thing,** as the identity check was built: the node's obstacle layer reads true depth from `x500_depth` with the delay, update rate, range limit, noise and missed thin objects measured in phase 13, and brake, step aside and path are proven on that. Then the camera-only estimate replaces the truth.
3. Contact sensing counts every touch; each run logs the nearest approach to any trunk.
4. Vary the walker's path, the tree seed, the light direction and the wind over many runs.
- **Done when:** 10 of 10 follows of 30 m with no contact and a nearest approach above the set distance, on true depth with the measured faults and then on the camera-only estimate, with the Pi in the loop.
- **Blender:** video test set 3, follow-through-trees clips with per-frame depth truth; selected Gazebo runs rendered again in the forest copy and scored with the trained models.

### Phase 15. Forest patrol (checkpoint 6)
1. The planned route (drawn inside the polygon through the surveyed gaps; not taught by carrying the drone, the owner's word of 2026-12-10) flown in the site world's forest polygon with the under-tree GPS zone on and the brake layer always active. The route may slide with the position error as long as the drone stays inside the boundary.
2. A box dropped on the route at a random point for the blocked-path test; a trunk moved 1 m onto the route to stand for GPS error against a real tree.
3. The flight-time budget from the roadmap applied: the route in two halves, or from the forest edge.
- **Done when:** 10 patrols with no contact, every blocked route ending in a hover and hand-back, with the Pi in the loop.
- **Blender:** none new.

### Phase 16. Hide and seek, the whole flight (checkpoint 7)
1. Site world, launch at the building, the crossing, the forest search by the planned route with look-round points, a still figure in the shirt hidden at a seeded random place among the trunks, a walking decoy.
2. All faults armed in turn: GPS zone, dropout, wind, low battery, node killed, camera covered.
3. Every run logged; the best and the worst three rendered again in the Blender forest copy.
- **Done when:** found in 9 of 10 seeded runs inside the flight-time budget with no wrong lock and no contact, every fault ending safely, with the Pi in the loop.
- **Blender:** the final models scored on video test sets 1 to 3 and the forest copy.

**What these simulations still cannot show:** twigs thinner than the tree list records, the real GPS behaviour between particular trunks, gusts under a canopy, glare and wet lenses, and real flight time. Checkpoint 4's measurements and the first flights at the forest edge cover those.

## Pass marks in one place
| Test | Phase | Pass |
|---|---|---|
| Takeoff, hover, land in Gazebo | 1 | Works; log saved (passed 2026-12-03) |
| Node killed during offboard | 4 | PX4 holds or lands, 10 of 10 (passed 2026-12-03) |
| Scripted target, 2 minutes | 5 | Central 40% of frame, 10 runs in a row (10 of 10 on 2026-12-03 with lock-on = first within 0.25; 9 of 10 strict) |
| Detector in the loop, 2 minutes | 6 | Same, 10 runs in a row (10 of 10 on 2026-12-05, colour identity) |
| Crossing figure | 6 | No switch, 10 of 10 (no switch in 106 crossings on 2026-12-05) |
| Target hidden about 2 s | 6 | Re-locked before the 3 s timeout in at least 9 of 10 (41 of 41 on 2026-12-05) |
| Lock held through the target's back | 6 | 10 turnarounds of 10 s or more, truth identity (12 of 12 on 2026-12-05) |
| Pi speed at 320 px | 7 | 5 FPS, 250 ms median, 400 ms p95 (passed 2026-12-04; Phase 6 test at the Pi's speed: float 5 of 5 on 2026-12-06) |
| Pi in the loop | 8 | Phase 6 test passes (10 of 10 on 2026-12-06, float detector, feed 15 fps, 3 detector threads) |
| Start-up with the target well off centre | 8A | No crossing of 0.4 on the far side (Pi speed: worst 0.21 in 7 starts on 2026-12-08, against 0.40 before the turn correction) |
| Slow follow, 3 minutes | 8A | 5 in a row at Pi speed: 50 m or more flown, 6-12 m for 90% of frames, never under 4 m, centred, no switch (5 of 5 on 2026-12-08: 128-131 m, 97-98% in band) |
| Bench kill test | 9 | Offboard loss reported and handled |
| Scene copy matches its Blender scene | 10A | At most 1% of 2,000 test points solid in Blender but free in the copy; ground within 0.3 m (2026-12-08: Grass and trees 0.0% and 0.000 m, Pine Ridge 0.35% and 0.052 m; five scenes to go) |
| Route through a scene copy | 10A | 10 of 10 flights in two copies with no contact and the nearest approach above the margin, PC then Pi in the loop |

## How you see the data
| What | Tool | When |
|---|---|---|
| The quad and the world in 3D | Gazebo window | Live |
| Map, attitude, battery, flight mode, arm and mode switches | QGroundControl | Live |
| Any MAVLink value plotted live | QGroundControl: Analyze Tools > MAVLink Inspector | Live |
| What the detector sees | The node draws boxes, track IDs and the lock on the frame in an OpenCV window, and saves an annotated video | Live, and saved for the final video |
| Full flight log | PX4's `.ulg` per flight under `build/px4_sitl_default/rootfs/log/`, opened in PlotJuggler | After each run |
| The node's own log | A CSV per run, plotted by `tools/plot_run.py` | After each run |

PX4's Flight Review site can also plot `.ulg` files, but logs uploaded there are public unless marked private, so local tools come first.

**Node CSV columns:** time, frame id, capture time, detection-done time, command-sent time, box centre x and y, box height, confidence, track id, identity score, identity mode, pixel error x, box-height error, yaw-rate command, forward-speed command, state (tracking, lost, holding), and in simulation the true target pixel position. Added in phase 8A: the offset the yaw loop used after the turn correction, the range estimate and its source, the ground and height ranges, the follow controller's distance and target speed, and PX4's local position and heading.

**Plots that matter:**
1. Pixel error over time for each run, with the central-40% band drawn on.
2. Latency histogram (command sent minus frame capture): median and 95th percentile.
3. Detector box against Gazebo's true target position. A real flight can't give this.
4. A summary table of the 10-run tests: runs passed, worst pixel error, wrong switches, time to re-lock.

## Known unknowns on this machine
- **Graphics in WSL:** settled in phase 1: without a setting Gazebo fell back to software drawing; `GALLIUM_DRIVER=d3d12` put it on the RTX card.
- **Frame rate:** whether Gazebo's camera keeps real time with walking figures and the detector running is unmeasured. If not, lower the camera resolution or run headless.
- **Gazebo memory growth (found in phase 5, cause found the same day):** drawing through WSL's D3D12 driver leaks (Gazebo issue gz-sim #2873, open). `run_sim.sh` now draws the server in software (flat memory, real time, about 5.5 CPU threads); the window still leaks, so use it only to watch. CPU load with the detector running is the next thing to watch.
- **Gazebo figures and YOLO:** the stock detector may not see Gazebo's figures as people. Ground-truth boxes keep the lock tests going if so.
- **Parameter names** above come from PX4's documentation of earlier releases; confirm each in v1.18.0.
- **PX4's Python packages** were installed into the system Python (the setup script uses `--break-system-packages`). If they clash with other Python work in WSL, move them to a virtual environment.

## When the Pi 4 is used
| Phase | Pi 4 |
|---|---|
| 0-6 | Not needed. Everything runs on the PC. |
| 7 | Benchmark; can start as soon as the Pi is set up. |
| 8 | Runs the node and detector against the simulation, over Ethernet. |
| 9 onward | Companion computer on the Pixhawk's serial port, later on the quad. |

## Pi 4 Model B setup
**OS: Raspberry Pi OS Lite, 64-bit** (the current release, written with Raspberry Pi Imager). Why this one:
- **Cameras:** Camera Module 3 and the AI Camera are supported through libcamera and the `rpicam` tools on Raspberry Pi OS first.
- **64-bit:** NCNN and the YOLO exports run faster on arm64, and the published Pi 4 YOLO figures use 64-bit.
- **Lite (no desktop):** more memory and CPU for the detector. Work on it over SSH.
- **Ubuntu Server** only if you later want ROS 2; camera support is weaker on it.

Setup steps:
1. In Raspberry Pi Imager, choose *Raspberry Pi OS Lite (64-bit)*; set the hostname, your user, an SSH key and the time zone. Leave Wi-Fi unset if you will use Ethernet.
2. Connect by Ethernet to the router (give the Pi a fixed address there) or straight to the PC.
3. Check the RAM with `free -h` (Pi 4s came in 1, 2, 4 and 8 GB; 2 GB or more is comfortable).
4. `sudo apt update && sudo apt full-upgrade`, then build tools (`build-essential`, `cmake`, `git`) and OpenCV.
5. MAVSDK and NCNN: built on the Pi, or arm64 release packages where they exist.
6. For Phase 9 only: turn on the hardware UART and turn off the serial login console (`raspi-config`; the PX4 companion page lists the `config.txt` lines).
7. On the bench the Pi takes power from its own USB-C supply. On the drone it comes from the second PM02 only, never both at once (BUILD_CHECKLIST section 4).

## Not tested in simulation
Inner-loop tuning of the real QAV250, vibration, wind, real camera blur and exposure, the radio link and the wiring. These are proved on the bench and in flight, in the order STAGED_PLAN gives. How well the shirt is recognised on a real camera is first seen in the drone's own flights; until then the vision track in STAGED_PLAN judges models on held-out simulated tests, and no step waits on filmed footage (the owner's direction, 2026-12-08).
