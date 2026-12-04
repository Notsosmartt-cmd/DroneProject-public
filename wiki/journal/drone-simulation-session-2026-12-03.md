---
title: >-
  Drone simulation session (2026-12-03)
category: journal
tags: [drone, decisions, simulation, gazebo, px4, mavsdk]
sources:
  - conversation:2026-12-03
created: 2026-12-03T00:00:00Z
updated: 2026-12-03T00:00:00Z
summary: >-
  Session record for 2026-12-03: the last training scene tested, the choice of Gazebo with PX4 as the one flight simulator, the install, the rewritten plans, simulation phases 1-5, tracking on/off, the Pocket as a joystick and the first hand flights, the Gazebo memory-leak investigation, the decisions taken and why, and what is still open.
provenance:
  extracted: 0.85
  inferred: 0.1
  ambiguous: 0.05
base_confidence: 0.8
lifecycle: draft
lifecycle_changed: 2026-12-03
---

# Drone simulation session (2026-12-03)

One long working session, recorded so later sessions don't repeat it. Commands and measured numbers are in `docs/SIM_SETUP.md`; the plan is `docs/SIM_PLAN.md`. Hub: [[projects/drone/drone-project-overview]].

## What was done, in order
1. **Last training scene:** the owner downloaded the BlendSwap "Grass and trees" scene; it was tested and kept as a training scene built from its parts (`sim/shirt_render/env_compose.py`). Seven downloaded scenes now work: four for training, three held out ([[references/drone-synthetic-shirt-data]]).
2. **Commit and merge:** the shirt-tracking design, synthetic-data pipeline and scene tests were committed and merged to `main`.
3. **Roadmap check:** the plans had not caught up with the QAV250 build or the tracking design; `docs/STAGED_PLAN.md` was rewritten for the QAV250, with a vision track, and `docs/SIM_PLAN.md` rewritten as phases 0-9 with pass marks.
4. **Simulator choice:** Gazebo with PX4 chosen as the only flight simulator (decision below).
5. **Install (phase 0):** PX4 v1.18.0 source in WSL; PX4's setup script installed Gazebo Harmonic 8.15.0 (the owner entered the sudo password); first build in 146 s.
6. **Phase 1, first flights:** takeoff to 2.5 m, hover and landing in the default and lawn worlds; Gazebo moved from CPU drawing to the RTX card; camera topic and settings recorded; logs found.
7. **Phase 2, ground station:** QGroundControl v5.1.5 installed on Windows (checksum checked against the official release), connected with no network change, flew the simulated quad; a log plotted. The joystick waits for the Pocket's cells.
8. **Phase 3, project world:** `shirt_lawn` with a blue-top target, a green crosser and a hiding box; `sitl.params`; `run_sim.sh` and `stop_sim.sh`; figure truth computed from their paths.
9. **Commit:** phases 1-3 committed on a new branch, `gazebo-sim` (not merged to `main`, no remote).
10. **Phase 4, the C++ node:** MAVSDK v4.3.0 unpacked without sudo; `node/` written, unit-tested, flown against SITL with a scripted target; 10 of 10 kill tests passed; a MAVSDK safety gap found and fixed.
11. **Vehicle model research:** which drone the simulation flies and how a QAV250 model could be built ([[references/drone-gazebo-vehicle-models]]).
12. **Commit:** phase 4 and the wiki pages committed on `gazebo-sim`.
13. **Phase 5, scripted target:** a truth bridge sends the target's true camera position to the node over UDP; height hold added; three sets of 10 two-minute runs (the second broken by Gazebo's memory growth); fault tests; the hiding box moved.
14. **Gazebo memory leak traced** to WSL's D3D12 driver (upstream issue and four local tests); server moved to software drawing; checked with a 3-minute flight. Hand-flying options and a tracking on/off design written up ([[references/drone-simulation-and-pi-setup]]).
15. **Tracking on/off built:** node `standby` mode, unit tests, a three-engagement simulation test (15 of 15 checks), kill tests re-run; `run_sim.sh` fixed for starts without a terminal; Pocket joystick steps written, waiting for the radio to be plugged in.
16. **Pocket as a USB joystick:** every try through the radio's bottom USB-C port failed ("Device Descriptor Request Failed", two cables, several PC ports). The top port worked at once (HID game controller, VID 1209 PID 4F54). Calibrated in QGroundControl (Q icon > Vehicle Configuration > Joystick), and PX4 received the sticks.
17. **First hand flights:** three armed periods. One climb past 20 m tripped the simulation geofence, and PX4 returned and landed by itself. `tools/flight_review.py` written to summarise and picture each flight; logs copied to `sim/flights/logs/`. A chase camera (`sim/gazebo/chase_cam.sh`) puts the window's view behind the drone.
18. **Window memory while flying:** 16.1 GB after 18.5 minutes on the RTX card. `sim/gazebo/reopen_window.sh` written to reopen the window without stopping the simulation. Simulation stopped, restarted and measured.
19. **Leak investigation** ([[references/drone-gazebo-wsl-memory-leak]]):
    - AMD card against RTX card against software drawing: memory, frame rate, CPU.
    - smaps: the growth is in anonymous malloc memory.
    - Windows GPU counters: about 60 MB a minute in the WSL VM worker on NVIDIA.
    - A new allocation tracer (`tools/leaktrace`) charged the growth to the Direct3D 12 layer below Mesa.
    - Upstream status and gz-sim PR speed read.
    - The window now draws on the AMD card by default.
20. **Leak cause confirmed and fixed for the window:**
    - Mesa 25.2.8's d3d12 `d3d12_get_cmd_signature` looks up `&key` instead of `key` (Mesa issue 16690, fixed upstream 2026-11-07, in 26.2.7+).
    - A one-byte patch to a private copy of Ubuntu's library (`sim/gazebo/patch_mesa_cmdsig.sh`) stopped the window's growth on both cards in a back-to-back test, and the frame rate rose.
    - `run_sim.sh` and `reopen_window.sh` use the copy when it exists. All of this is logged in [[references/drone-gazebo-wsl-memory-leak]].
21. **Server on a card (after midnight, 2026-12-04):** with the patched Mesa the server draws the drone's camera on the AMD card. Its CPU use fell from 642% to about 80%, the camera reached its full 30 fps, the real-time factor held at 1.00 (the dips came from software drawing), and memory stayed flat. It is now the default.
22. **Mesa 26.2.8 installed locally:** built without sudo into `~/opt/mesa-26.2.8` from the checked official tarball (tools and headers from Ubuntu's archive unpacked locally). Both Gazebo processes use it on the AMD card through `sim/gazebo/mesa_env.sh`: Mesa 26.2.8 confirmed in Ogre's log, memory flat, real time held, camera at 30 fps.

## Decisions and why
| Decision | Why |
|---|---|
| **Gazebo Harmonic with PX4 SITL in WSL is the one flight simulator;** Isaac Sim set aside | Isaac's PX4 bridge (Pegasus) is documented for Ubuntu 22.04; the RTX 5060 Ti is below NVIDIA's reference card; its ready scenes are mostly indoor. Gazebo runs the same PX4 code that will fly |
| **Blender stays for training images;** real video proves the shirt classifier; the Pi 4 measures speed | Gazebo's rendering is game-like; Blender's path tracing is closer to photographs |
| **Stock `x500_mono_cam` model for now** | PX4 has no QAV250 model; the node sends only velocity and yaw-rate setpoints, so its logic carries over. A QAV250 model waits for real measurements (recommendation on the models page) |
| **`GALLIUM_DRIVER=d3d12`** for Gazebo | Without it Gazebo drew on the CPU (llvmpipe); with it, the RTX card and real time |
| **`GZ_PARTITION=px4sim`** | A separately opened Gazebo window captured PX4's connection |
| **QGroundControl on Windows, linked by a PX4 MAVLink stream to the WSL gateway;** WSL networking left at its default | No Windows setting changes; the address is looked up at each start, so restarts don't matter. Mirrored networking stays an option for phase 8 |
| **Project world generated by a script** (`sim/gazebo/make_world.py`), figure models generated from the Fuel download and kept out of git | Reproducible; third-party meshes stay local |
| **Waypoints every 0.25 m** | Gazebo smooths actor motion between sparse waypoints, which put the computed truth up to 0.4 m off |
| **Figure truth from the scripted paths** (`tools/actor_truth.py`) | Gazebo Harmonic does not publish actor positions; checked against the camera within 1-3 px |
| **`run_sim.sh` starts Gazebo itself and PX4 attaches** (`PX4_GZ_STANDALONE=1`) | PX4's launcher resets the worlds folder to its own |
| **Simulation parameters via `PX4_PARAM_<name>` variables** | Loads `sitl.params` without editing PX4 |
| **Parameter values:** offboard loss 1.0 s then Hold; offboard allowed without radio (simulation only); geofence 40 m out, 20 m up, then Return; 3 m/s and 45°/s limits | Second layer behind the node's own caps; Hold keeps the aircraft in place for the pilot |
| **MAVSDK unpacked into `~/opt/mavsdk`** rather than installed | Installing a .deb needs the sudo password; the package has no dependencies |
| **Node as a companion computer** (MAVSDK component type), **velocity-body setpoints** at 20 Hz | Matches the real drone (Pi beside the Pixhawk); forward speed and yaw rate are what the tracking design needs |
| **Safety state machine:** tracking → lost (0.5 s, last command fades) → holding (zero velocity) → stopped at 3 s; stopped is final; leaving Offboard or losing the link also stops it | The pilot keeps control: the node never re-enters Offboard by itself |
| **On a 3 s loss the node asks PX4 for Hold** (`on_lost_stop = hold`); when the pilot takes over it goes quiet without any mode request | MAVSDK keeps re-sending the last setpoint unless its offboard sender is stopped; asking for Hold is deterministic, and the pilot's chosen mode must stand |
| **`auto_takeoff` and `start_offboard` only in the simulation config** | On the real drone the pilot takes off and switches to Offboard from the radio |
| **Unit tests with a small built-in harness** | No test library installed (no sudo) |
| **Work committed on branch `gazebo-sim`** | The project's rule is to branch before committing; `main` holds the earlier merged work |
| **`.gitattributes` keeps `.sh`, `.params`, `.sdf` in Linux line endings** | Git on this PC converts to Windows endings on checkout, which would break bash in WSL |
| **Phase 5 target from a truth bridge over UDP** (`tools/truth_bridge.py`), not from C++ code inside the node | Keeps Gazebo libraries out of the node; the same UDP interface can carry detections from another machine in phase 8 |
| **The node's UDP sightings go stale after 0.3 s** | A stopped sender leads to the lost-target timers, never to an old command |
| **Height hold in the node** (0.8 m/s per metre, cap 0.5 m/s) | Velocity-only setpoints let the height creep |
| **Yaw gain 50 and filter 0.2 s** (from 40 and 0.3 s) | The first set's failure came from a slow start after Offboard; steady lag also dropped (95th percentile 0.21 → 0.175) |
| **Long test sets headless** | The Gazebo window grew to 26.9 GB in 40 minutes and starved PX4 |
| **Gazebo server draws in software by default** (`run_sim.sh`; `--server-gpu` to undo) | The leak is in WSL's D3D12 driver (gz-sim #2873); measured flat and still real time in software, at about 5.5 CPU threads |
| **Hiding box moved to (6.5, 2.5), 0.8 x 1.2 m** | The first box hid the target 4.2 s per lap; phase 6 tests a hide of about 2 s against the 3 s timeout |
| **Tracking on/off by the pilot's mode switch** (`standby = true`; default off) | Lets the pilot fly by hand, hand over, and take back as often as wanted; the node still never selects Offboard itself |
| **In standby, re-engage only after PX4 has been seen out of Offboard; zero setpoints only outside Offboard** | A Hold request still in flight, or zero setpoints during Offboard, would otherwise re-engage the node or keep PX4 in Offboard |
| **Standby holds the height at engagement**, not the configured 2.5 m | The pilot may hand over at any height; jumping to 2.5 m would surprise them |
| **Pilot hand-back sends no mode request; target loss asks for Hold** | Same rules as before standby: the pilot's chosen mode stands |
| **Pocket on its top USB-C port** | The bottom port never answered Windows; the top port enumerated at once |
| **No laptop needed in real flight** | The Pocket flies the Pixhawk through the receiver; QGroundControl is for setup at home |
| **Chase camera on by default** (`chase_cam.sh`, 4 m behind, 1.5 m up) | The owner couldn't tell forward from the default diagonal view |
| **Window draws on the AMD card by default** (`--gpu NVIDIA` to switch) | Same scene: about 165 MB/min on AMD against about 750 on NVIDIA, both about 100+ fps |
| **Window stays on a graphics card, not software** | Software drawing doesn't leak but gives 11 fps, too choppy to fly by hand |
| **The window loads a patched private copy of Ubuntu's Mesa** (`~/mesa-cmdsig-fix`), not a system-wide Mesa upgrade | Proves and fixes the cause without sudo or touching system packages; a Mesa of 26.2.7 or later makes it unnecessary |
| **Mesa 26.2.8 built into `~/opt`, used only by the Gazebo processes** (Ubuntu's Mesa left installed) | The owner asked for it locally; no sudo; nothing else on the system changes; the build script is repeatable |
| **The server draws the drone's camera on the AMD card with the patched Mesa** (`--server-software` to undo) | 642% → about 80% CPU, full camera rate, steady real time; NVIDIA left free for the detector later |
| **Flight logs reviewed with `tools/flight_review.py`, kept in `sim/flights/` (not in git)** | A repeatable summary and picture per flight; logs are tens to hundreds of MB |
| **Phase 5 pass rule proposed:** the 2-minute window starts when the target is first within 0.25 of centre (open: owner to accept) | Counting from the first sample inside 0.4 fails one run per set by under 0.01, in the first 0.45 s, because PX4 limits yaw acceleration (20°/s²) |

## Findings worth remembering
- PX4 v1.18's x500 airframe sets `NAV_DLL_ACT` 2: no arming without a ground station.
- QGroundControl v5.1.5 needs confirm buttons held, not clicked.
- Position and Altitude modes need stick input; refused with no joystick.
- Simulation PX4 logs from boot until disarm (`SDLOG_MODE` 1).
- The figure's jeans are dark blue: a colour check must sample the torso.
- The stock x500's front propeller shows in the top right of the camera frame.
- Velocity-only setpoints let hover height creep down a few centimetres per session.
- Killing or freezing the node gives "Connection to mission computer lost", then PX4's failsafe Hold.
- The Gazebo window process grew to 26.9 GB in 40 minutes and the headless server about 135 MB a minute (walking figures, camera, D3D12).
- PX4 limits yaw acceleration in Offboard yaw-rate control (`MPC_YAWRAUTO_ACC` 20°/s²), which sets how fast lock-on can turn the drone.
- QGroundControl 5.1 has no "Vehicle Setup" menu item; it is Q icon > Vehicle Configuration.
- PX4 disarms an armed drone that hasn't taken off within about 10 s.
- The simulated battery drains to 50% in about a minute and stays there.
- The percentage in the Gazebo window's bottom right is the real-time factor, not memory; brief dips to 0.1-0.6 happened with every drawing path.
- A Gazebo window drawing on AMD once ignored SIGTERM; `reopen_window.sh` now falls back to SIGKILL.
- The leak's memory sat in the Direct3D 12 layer below Mesa (NVIDIA's driver on NVIDIA, Microsoft's `libd3d12.so` on AMD), but the cause was Mesa: it created a new command signature on every indirect draw and never released it (Mesa issue 16690).

## Open after this session
- Add the two Gazebo graphics lines to `~/.bashrc` in Ubuntu (the owner's file; an edit was not permitted).
- Commit phase 4 (the `node/` code and docs) and decide when to merge `gazebo-sim` into `main`.

- Phase 5 lock-on rule: accept the 0.25 acquired-target window or tighten the test; then phase 6.
- Gazebo memory: fixed for the window with the patched Mesa. The server also draws on a card now, and both use a local Mesa 26.2.8 build. Optionally tell gz-sim #2873 about the Mesa fix ([[references/drone-gazebo-wsl-memory-leak]]).
- The real-time factor dips came from drawing the drone's camera in software; they stopped once the server drew on a card.
- Hand flying: about 5 minutes flown so far against the 3-hour aim; practise Position, then Altitude mode.
- Tracking on/off in flight: built and tested in simulation with a stand-in pilot; try it with the Pocket's sticks. The Pocket's switches arrive as channels, not buttons, so mapping them to modes needs an EdgeTX setting.
- Not tested in phase 4: cutting the network path (needs sudo); QGroundControl's display of the failsafe events.
- A QAV250 model: weigh the finished aircraft, measure the frame, get hover throttle from the first real flights.

## Related
- [[references/drone-simulation-and-pi-setup]]
- [[references/drone-gazebo-wsl-memory-leak]]
- [[references/drone-gazebo-vehicle-models]]
- [[references/drone-synthetic-shirt-data]]
