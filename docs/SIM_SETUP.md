# Simulation setup: commands that have worked on this PC

Only commands that have actually run here go in this file, with the date and what they showed. The plan they come from is [SIM_PLAN.md](SIM_PLAN.md). Everything runs in WSL2 Ubuntu 24.04, from `~/PX4-Autopilot` (PX4 v1.18.0) unless it says otherwise.

## Phase 1: first flight (passed 2026-12-03)

### Environment for every run
```bash
export GALLIUM_DRIVER=d3d12                    # draw on a graphics card; without it Gazebo falls back to the CPU
export MESA_D3D12_DEFAULT_ADAPTER_NAME=AMD     # the RX 6700 XT: Gazebo's card since 2026-12-03 (was NVIDIA on the first flights)
export GZ_PARTITION=px4sim                     # keep PX4's Gazebo apart from any other Gazebo window that is open
```
- **Graphics card:** with no setting, Gazebo's renderer reported `llvmpipe` (software drawing on the CPU). With `GALLIUM_DRIVER=d3d12` it reported `D3D12 (NVIDIA GeForce RTX 5060 Ti)`, read from `~/.gz/rendering/ogre2.log` (line `GL_RENDERER`). The adapter-name variable alone was not tested; with both set the RTX card was used.
- **Corrected 2026-12-09:** the block above first read `NVIDIA` (the first flights' card). `run_sim.sh`, `reopen_window.sh`, `tools/layout_check.py` and `tools/figure_check.py` all pick AMD; the last run's `ogre2.log` reads `D3D12 (AMD Radeon RX 6700 XT)`.
- **To make it permanent**, add the first two lines to `~/.bashrc` in Ubuntu (not done yet; it is the owner's file to edit).
- **Why the partition:** a Gazebo window opened separately had the "shapes" world loaded, and PX4 attached to it ("gazebo already running world: shapes") instead of starting its own. With `GZ_PARTITION` set, PX4 starts and talks only to its own Gazebo. Any `gz topic` command needs the same `GZ_PARTITION` to see that simulation.

### Fly the plain quad
```bash
cd ~/PX4-Autopilot
make px4_sitl gz_x500            # Gazebo window opens; PX4 shell prompt is pxh>
```
In the `pxh>` shell (or from a second terminal, `build/px4_sitl_default/bin/px4-commander <command>`):
```
param set NAV_DLL_ACT 0     # see the note below; simulation only, set it back after
commander takeoff           # climbs to the default 2.5 m and holds
commander land              # lands, then disarms by itself
param set NAV_DLL_ACT 2
```
- **Arming without a ground station:** PX4 v1.18.0 has `NAV_DLL_ACT` = 2 (Return on data-link loss) by default, and with that set it refuses to arm with no ground station connected ("Preflight Fail: No connection to the GCS"). Setting it to 0 allowed arming for these tests. From phase 2 on, QGroundControl or the MAVSDK node is the ground-station link and the default stays. PX4 saves parameter changes in `build/px4_sitl_default/rootfs/`, so set it back after a test.
- **Result, run 1 (default world, CPU drawing):** height 1.6 m at about 6 s after the command, 2.47 m at 20 s, held; landing detected and disarmed by landing. Height read with `px4-listener vehicle_local_position` (PX4 reports z downward, so -2.47 = 2.47 m up).

### Camera model
```bash
make px4_sitl gz_x500_mono_cam
gz topic -l | grep -E "image|camera_info"
```
| Item | Value | Source |
|---|---|---|
| Image topic | `/world/<world>/model/x500_mono_cam_0/link/camera_link/sensor/camera/image` | `gz topic -l` (default and lawn worlds) |
| Camera info topic | same path ending `/camera_info` | `gz topic -l` |
| Image | 1280 x 960, `RGB_INT8` | one frame read with `gz topic -e` |
| Horizontal field of view | 1.74 rad (99.7°) | `Tools/simulation/gz/models/mono_cam/model.sdf` |
| Focal length, centre | fx = fy = 539.94 px, centre (640, 480), no distortion | `camera_info` |
| Update rate | 30 Hz as set in the SDF; the delivered rate was not measured | `mono_cam/model.sdf` |
| Clip | 0.1 m to 3,000 m | `mono_cam/model.sdf` |
- **Simulation speed:** real-time factor 0.9999 with the window open and drawing on the RTX card, in both the default and the lawn world, read from `gz topic -e -t /world/<world>/stats -n 1`. Not measured with walking figures or the detector running.
- **Saving a frame:** `python3 -I tools/gz_grab_frame.py <image topic> out.ppm` (uses the Gazebo Python bindings installed with Gazebo). A saved frame from the lawn world showed a flat green plane under a sky.

### Stock world
```bash
PX4_GZ_WORLD=lawn make px4_sitl gz_x500_mono_cam
```
- Took off to 2.53 m, held, landed and disarmed. The lawn world is a flat green ground with a sky and nothing on it, so the project world (phase 3) has to add the people and objects.

### Without a window
```bash
HEADLESS=1 make px4_sitl gz_x500_mono_cam
```
- Only the Gazebo server runs (no window process); the camera still delivered frames; real-time factor 0.9995.

### Flight logs
- One `.ulg` per armed period under `build/px4_sitl_default/rootfs/log/<date>/`. File names are in UTC (a 10:27 local start is `15_27_44.ulg`).
- Phase 1 logs: `15_27_44.ulg` (22.8 MB, default world, takeoff and landing) and `15_38_41.ulg` (9.1 MB, lawn world, takeoff and landing). Not yet opened in a log viewer (phase 2).

### Stopping
- An interrupt to PX4 (what Ctrl-C sends) stopped it cleanly and closed the log.
- From another terminal: `bash sim/gazebo/stop_sim.sh` (from the repo, in WSL at `/mnt/g/DroneProject`). It stops PX4 and the Gazebo processes PX4 started, and leaves any Gazebo window you opened yourself.

## Phase 2: ground station and logs (passed 2026-12-03, joystick still to do)

### QGroundControl on Windows
- **Version:** QGroundControl v5.1.5, the stable Windows installer `QGroundControl-installer-AMD64.exe` (135,445,404 bytes) linked from the stable 5.1 download page of docs.qgroundcontrol.com. The file is not code-signed; its SHA-256 `5c3435932446461f5bee5b6d2fe9ef977ca9b471eeb894e26e6b9209f09d0374` matches the checksum on the official GitHub release v5.1.5 (mavlink/qgroundcontrol, published 2026-10-01). Kept in `sources/downloads/qgroundcontrol/` (not in git).
- **Installed** with the installer's silent switch (`/S`) after the owner approved the Windows UAC prompt, into `C:\Program Files\QGroundControl\`. Program: `bin\QGroundControl.exe`. The installer added an inbound firewall rule for QGroundControl; it listens on UDP 14550 for vehicles.

### Connecting QGroundControl to PX4 in WSL (default WSL networking)
QGroundControl needs no link set up. Instead PX4 is told to send to the Windows side of WSL's network, where QGroundControl listens. With the simulation running, in a second Ubuntu terminal:
```bash
cd ~/PX4-Autopilot/build/px4_sitl_default
GW=$(ip route show default | awk '{print $3}')    # the Windows host as WSL sees it (172.17.224.1 on 2026-12-03)
./bin/px4-mavlink start -u 14557 -r 4000000 -t $GW -o 14550
```
(or in the `pxh>` shell: `mavlink start -u 14557 -r 4000000 -t <address> -o 14550`).
- Within seconds QGroundControl showed the quad at PX4's default home (Irchel park, Zurich), and PX4 printed "Ready for takeoff!": QGroundControl's heartbeat counts as the ground-station link, so `NAV_DLL_ACT` stays at its default of 2.
- The address is looked up each time, so WSL restarts don't matter. The extra link lasts until PX4 stops; `run_sim.sh` (phase 3) will start it.
- The way the plan first described (a UDP link in QGroundControl to the WSL address, port 18570) was not needed. WSL's mirrored networking was not needed either and was not changed.

### Flying from QGroundControl
- **Takeoff:** the Takeoff button on the left, then **press and hold** the confirm button that appears at the top (a click is not enough in v5.1.5). PX4: "Armed by external command", "Takeoff detected". It climbed to QGroundControl's default 10 ft (3.05 m) and switched to Hold.
- **Mode menu:** click the mode name (e.g. "Hold") at the top, click a mode, then hold it to confirm. Position mode was refused: "Switching to Position is currently not available". Position and Altitude need stick input, and no joystick is connected yet.
- **Land:** the Land button on the left, then hold the confirm button at the top. Landing detected, disarmed by landing; QGroundControl showed 1 min 23 s of flight.
- Log of this flight: `16_04_50.ulg`.

### Reading a log
```bash
python3 -P /mnt/g/DroneProject/tools/ulog_plot.py <log.ulg> <out.png>
```
- Plots height and height setpoint, climb rate, flight mode and arming, cropped to the armed period. Uses pyulog and matplotlib, already installed by PX4's setup script (in the user's Python packages, so not with `-I`). It drops samples whose timestamps fall outside the log, as one status sample did.
- From `16_04_50.ulg`: height followed the setpoint to 3.08 m; climb peaked near 1.0 m/s; descent about 0.7 m/s; modes Takeoff, Hold, Land; armed only during the flight.
- **Log size:** simulation PX4 logs from boot until disarm (`SDLOG_MODE` = 1), so time spent waiting before a flight ends up in the file (`16_04_50.ulg`: 1,743 s, 387 MB). Delete old logs from `rootfs/log/` now and then.
- PlotJuggler was not installed; the script covers the phase 2 check. PlotJuggler remains an option for browsing logs by hand.

### Phase 2: the RadioMaster Pocket as a joystick
The owner has the two 18650 cells (2026-12-03). Windows recognises the Pocket as a joystick (2026-12-03); calibration in QGroundControl is not done yet. The steps, from the QGroundControl 5.1 docs and EdgeTX's USB modes:
1. Fit the cells, power the radio on.
2. Connect it to the PC with a USB-C cable that carries data, plugged into the radio's **top** USB-C port. Through the bottom port every try failed (2026-12-03, two cables, several PC ports): Windows showed "Unknown USB Device (Device Descriptor Request Failed)" and the radio showed no USB prompt.
3. With Radio Setup > USB mode set to **Joystick** (or answering the plug-in prompt with **USB Joystick (HID)**), Windows lists "HID-compliant game controller", `USB\VID_1209&PID_4F54` (seen 2026-12-03).
4. Start the simulation (`bash sim/gazebo/run_sim.sh`); QGroundControl connects as before.
5. QGroundControl 5.1: click the **Q** icon at the top left, then **Vehicle Configuration**, then **Joystick** in the left column (shown only while a vehicle is connected). Done 2026-12-03: the Pocket's sticks came in as axes 0-3 (roll, pitch, throttle, yaw) and its switches as channels 5-8, not buttons. PX4's `manual_control_input` stayed "never published" right after calibration and showed the sticks (valid, MAVLink source) within about 2 minutes, after the owner was asked to go to Fly View and move the sticks. Pick the Pocket, calibrate the sticks (mode 2: throttle and yaw on the left). The joystick is enabled at the end of calibration.
6. Map buttons for Position, Offboard, Arm and Hold if the Pocket's switches show as buttons; otherwise use the mode menu.
7. Fly Position mode: takeoff, hover, landing; then Altitude mode. Aim for 3 hours before the first real flight (Stage 1).

### First hand flights with the Pocket (2026-12-03)
- **Reviewing flights:** `python3 -P tools/flight_review.py` (in WSL, from the repo) reads every PX4 log from the last 24 hours, or `--since <UTC date>`, or the logs named. For each armed period it prints the modes in order and time in each, height, distance, speeds, steepest tilt, how much the sticks were used, touchdown, failsafes with their cause, and how it ended. It saves a picture (track from above coloured by mode, height, speeds, sticks) to `sim/flights/` (not in git) and appends the text to `sim/flights/flights.md`.
- **Results:** three armed periods. 21:33, armed 11 s and never left the ground (PX4 disarms an armed drone that doesn't take off). 21:37, 130 s: Takeoff, then Position by hand up to 20.5 m and out to 10.1 m, top speed 3.1 m/s, steepest tilt 30°; the climb past 20 m tripped the simulation geofence (`GF_MAX_VER_DIST 20`, `GF_ACTION 3` in `sitl.params`), PX4 went to Hold then Return and landed at the takeoff point. 21:43: Position mode, still flying when read.
- The simulated battery drains to 50% within about a minute and stays there (`SIM_BAT_DRAIN` 60 s); it says nothing about real flight time.
- **The window's memory leak while hand flying:** the Gazebo window process (`gz sim -g`, drawing on the RTX card) held 16.1 GB after 18.5 minutes and grew 150 MB every 10 s (about 0.9 GB a minute). The server, drawing in software, held 1.2 GB and used about 6 CPU threads (612%). WSL has 32 GB. The percentage in the window's bottom right is the real-time factor (simulation speed as a share of real time), not memory: three readings 10 s apart were 0.997, a drop, then 0.147. Real time was 1.000 at the start of the session. Not yet measured whether the slowdown follows the window's growth.
- **Saved logs:** `sim/flights/logs/` (not in git) holds copies of the 21:37 and 21:43 flights, named by local start time. The 21:43 flight: 156 s in Position mode, up to 17.0 m and 22.0 m out, top speed 4.7 m/s, steepest tilt 37°, landed 21.8 m from the takeoff point at 0.7 m/s.
- **Chase camera:** `bash sim/gazebo/chase_cam.sh [behind_m] [above_m]` (defaults 4 and 1.5) makes the window's view follow behind the drone and turn with it. `run_sim.sh` and `reopen_window.sh` now call it. It publishes a `gz.msgs.CameraTrack` (FOLLOW mode) on `/gui/track`, read by Gazebo's CameraTracking plugin. That plugin follows in the drone's own frame, so the camera also rises and falls a little as the drone pitches. Esc in the window stops following. Checked on 2026-12-03: the plugin echoed FOLLOW of `x500_mono_cam_0` at (-4, 0, 1.5) on `/gui/currently_tracked`.
- **Load after a restart, drone on the ground, window open (2026-12-03):** server 562% CPU (about 5.6 threads, drawing the camera in software), window 79%, PX4 21%; WSL in all used about 22% of its 32 threads. The RTX 5060 Ti showed 24-26% use and 1.9 of 16.3 GB of its memory (`nvidia-smi`). Real-time factor readings: 0.276, 0.298, then 1.000, 1.003, 0.999. The single low readings came with a fresh window, so the dips are not only from the window's memory growth; not yet explained.
- **What the PC has:** Intel Core i9-13900K (24 cores, 32 threads), 64 GB, an AMD Radeon RX 6700 XT and an NVIDIA GeForce RTX 5060 Ti. `run_sim.sh` draws the server and the window on the AMD card (`MESA_D3D12_DEFAULT_ADAPTER_NAME=AMD`; `--gpu NVIDIA` picks the other), which leaves the NVIDIA card to rendering and training; always start Gazebo through `run_sim.sh` (or with `mesa_env.sh`'s settings), since a bare `gz sim` draws in software. There is no `.wslconfig`, so WSL gets all 32 threads and half the memory (32 GB), shared as needed, not fixed per program. `processors=` and `memory=` in `%UserProfile%\.wslconfig` change that.
- **AMD against NVIDIA for the window (2026-12-03, one run each, same scene: drone on the ground, chase camera, figures walking, 120 s after a 20 s settle):** AMD RX 6700 XT 739 → 1,082 MB, **about 170 MB a minute**, window 64% CPU; RTX 5060 Ti 945 → 2,504 MB, **about 780 MB a minute**, 77% CPU. Gazebo's log confirmed the card (`GL_RENDERER = D3D12 (AMD Radeon RX 6700 XT)`). Real-time factor dips (0.26-0.65) came on both cards, so the card doesn't cause them. Both scripts now default to the AMD card for the window; `--gpu NVIDIA` picks the RTX card.
- **Software against hardware drawing for the window (2026-12-03, 120 s each, same scene; frame rate from Mesa's `GALLIUM_HUD=fps` dumped to a file):**

  | Window drawn by | Memory growth | Frames per second (mean, lowest) | Window CPU |
  |---|---|---|---|
  | CPU (`--software`, llvmpipe) | none (927 → 929 MB) | 11.2, 9.8 | 240% |
  | AMD RX 6700 XT | 163 MB/min | 112.6, 94.0 | 67% |
  | RTX 5060 Ti | 736 MB/min | 100.7, 90.7 | 76% |

  Hardware drawing is about ten times smoother. Software drawing stops the leak but runs at about 11 frames a second, too choppy for flying by hand. Real-time factor dips came with all three.
- **Where the window's memory grows (2026-12-03):**
  - **Linux side:** `/proc/<pid>/smaps` showed the growth in anonymous memory (new 64 MB malloc arenas from non-main threads), not in shared memory or `/dev/dxg` mappings.
  - **Windows side:** the WSL VM worker's (`vmwp`) shared GPU memory on the NVIDIA card grew about 60 MB a minute while the NVIDIA window ran, read from the `GPU Process Memory` counters; the AMD run was not covered.
  - **By library:** `tools/leaktrace/leaktrace.c` (preloaded into the window only, `WINDOW_PRELOAD=` in `reopen_window.sh`) charges each live allocation to the first library on the stack that isn't libc, libstdc++ or libgcc. Over 120 s of steady running:
    - **NVIDIA:** `libnvwgf2umx.so` (NVIDIA's Direct3D 12 user-mode driver for WSL) +747 MB.
    - **AMD:** `libd3d12.so` (Microsoft's Direct3D 12 runtime for WSL) +219 MB, with AMD's `amdxc64.so` flat.
    - **Both:** Mesa's `libgallium` grew about 9 MB and `libd3d12core.so` about 6 MB. Ogre, Qt, sdformat and gz-common were flat.
  - **What this shows:** the memory is held below Mesa, in the Direct3D 12 layer (NVIDIA's driver, or Microsoft's runtime on AMD). It does not show who forgot to release it. A Direct3D 12 object that Mesa creates and never releases would also show up as memory in the driver. One lead, unconfirmed: a report (misfiled in another project's tracker, closed 2025-10-27) says Mesa's d3d12 `d3d12_get_cmd_signature` cache looks up `&key` instead of `key`, which would create a new command signature on every indirect draw. Ogre-Next draws indirectly. The Mesa source was not read to check it.
  - **How to narrow it further:** record the second library on the stack (which part of Mesa calls the driver) and count Direct3D 12 object creations per frame. Build Mesa from source with the `&key` change, or run a newer Mesa, and see whether the growth stops. Run the D3D12 debug layer for object-lifetime reports.
- **Cause found and fixed for the window (2026-12-03):**
  - **The bug:** Mesa 25.2.8's d3d12 driver looks up its command-signature cache with `&key` instead of `key` (`d3d12_cmd_signature.cpp`), so it creates a new `ID3D12CommandSignature` on every indirect draw and never releases it. This is Mesa issue 16690, fixed upstream on 2026-11-07 in Mesa 26.2.7, 26.2.8 and 26.3.1. The source was read through Mesa's GitLab API.
  - **The patch:** `bash sim/gazebo/patch_mesa_cmdsig.sh` copies Ubuntu's `libgallium-25.2.8` to `~/mesa-cmdsig-fix/` and changes one byte at 0xd83032 (`lea` to `mov`, the same fix in machine code). It checks the bytes and the surrounding instructions first, and refuses to patch any other Mesa build.
  - **Back-to-back test, 120 s each:**

    | Card | Ubuntu's Mesa | Patched copy |
    |---|---|---|
    | RTX 5060 Ti | 754 MB/min, 106 fps | **0 MB/min**, 113 fps |
    | AMD RX 6700 XT | 127 MB/min, 93 fps | **0 MB/min**, 118 fps |

  - **Now in use:** `run_sim.sh` and `reopen_window.sh` load the copy for the window whenever it exists (`reopen_window.sh --ubuntu-mesa` to compare).
  - **Unchanged:** real-time factor dips remained with the patch; their cause is separate and still unknown. The server still draws in software; with the patch it could move to a card (not yet measured).
- **The server on a card with the patched Mesa (2026-12-04):** headless, 124 s each, PX4 running; camera rate counted from `/world/shirt_lawn/model/x500_mono_cam_0/link/camera_link/sensor/camera/image` for 10 s:

  | Server draws on | Server memory | Server CPU | Camera frames per second | Real-time factor (7 readings) |
  |---|---|---|---|---|
  | CPU (llvmpipe) | 1,222 → 1,239 MB | 642% | 26.0 wall (30.0 sim) | 1.00, 0.39, 0.37, 0.94, 1.00, 1.00, 1.00 |
  | AMD RX 6700 XT, patched | 948 → 959 MB | 84% | 30.0 | all 1.00 |
  | RTX 5060 Ti, patched | 947 → 948 MB | 78% | 30.0 | all 1.00 |

  The camera frames matched (same scene, mean pixel 178-180; picture in `sim/flights/server_camera_frames_2026-12-04.png`). Drawing the camera in software was what slowed the simulation, and the dips stop on a card.
- **Full setup after the change** (server and window on the AMD card, patched Mesa, 193 s): server 924 → 931 MB at 62% CPU, window flat at 604 MB at 57%, PX4 23%; real-time factor 1.00 in all 13 readings; WSL 2.2 GB used. `run_sim.sh` now puts the server on the card by default when the patched copy exists (`--server-software` to force software).
- **Mesa 26.2.8 built locally for the simulation (2026-12-04):**
  - **What and where:** `bash sim/gazebo/build_mesa.sh` builds Mesa 26.2.8, which has the leak fix, into `~/opt/mesa-26.2.8`, with no sudo. It builds only the d3d12 driver: GLX through glvnd, EGL and GBM, no LLVM, no Vulkan.
  - **Inputs:** the official tarball from archive.mesa3d.org (65.6 MB), checked against the SHA256 in Mesa's own `docs/relnotes/26.2.8.rst`. bison, flex, m4 and the missing xcb, xshmfence and Xxf86vm headers came from Ubuntu's archive with `apt-get download`, unpacked into `~/mesa-build/sysroot`. meson 1.12.1 and mako came from PyPI with `pip --target`. DirectX-Headers came through Mesa's meson wrap.
  - **Build fixes needed:** the unpacked xcb headers need the system's `xcb.h` linked in beside them, and `CPATH` must point at the local headers.
  - **How the simulation uses it:** `sim/gazebo/mesa_env.sh` picks the Mesa for both Gazebo processes, in this order: the local build, else the patched copy, else Ubuntu's. It sets `LD_LIBRARY_PATH`, `LIBGL_DRIVERS_PATH`, `__GLX_VENDOR_LIBRARY_NAME=mesa` and `__EGL_VENDOR_LIBRARY_FILENAMES`, for the Gazebo processes only. Ubuntu's Mesa stays installed and is still used for software drawing and everything else.
  - **Checked after a restart, 203 s:**
    - Both processes loaded `libgallium-26.2.8.so` with AMD's `amdxc64.so`, and Ogre reported `GL_VERSION = 4.6 (Core Profile) Mesa 26.2.8` and `GL_RENDERER = D3D12 (AMD Radeon RX 6700 XT)`.
    - Server 887 → 891 MB at 55% CPU; window flat at 598 MB at 53%; PX4 20%.
    - Real-time factor 1.00 in all 12 readings; drone camera at 30 fps (mean pixel 180, as before).
  - **The patched copy** (`~/mesa-cmdsig-fix`) is now only a fallback and can be deleted.
- **PR speed in gz-sim (GitHub search, 2026-12-03):** 447 PRs merged from 2026-06-01 to 2026-12-03. Of 100 sampled, the median was 1 day from opening to merge, 75th percentile 4.1 days, 90th 13.1 days. Many are maintainers' own and version ports. 186 PRs open.
- **The leak upstream (read 2026-12-03):** gz-sim #2873 is still open, with no fix, assignee or linked change since the 2026-10-03 comment. No Mesa or WSLg bug for it was found. No report was found of it on native Linux with NVIDIA's driver. Gazebo is open source (Apache-2.0), run by the Open Source Robotics Alliance.
- **Fix to use:** `bash sim/gazebo/reopen_window.sh` closes the window and opens a fresh one; the server, PX4 and QGroundControl keep running. `--software` draws the window on the CPU instead, which should avoid the D3D12 leak; its speed and memory are not yet measured.

### Tracking on and off by mode switch (node `standby = true`)
- Run the node with `standby=true auto_takeoff=false start_offboard=false source=udp` (and the truth bridge) while flying by hand: selecting **Offboard** engages tracking and holds the height it was engaged at; selecting **any other mode** hands the aircraft straight back (no mode request from the node); the node waits again and the same switch re-engages it, as often as wanted. A 3 s target loss asks PX4 for Hold and also returns to waiting. Only a lost link ends the run.
- The node streams zero setpoints only while PX4 is out of Offboard, and after a drop it waits until PX4 has been seen out of Offboard before it can engage again, so a Hold request still in flight cannot re-engage it.
- **Test (`bash node/tests/standby_test.sh 20`, 2026-12-03):** a stand-in pilot switched modes from the PX4 shell (Hold stands in for Position, which PX4 refuses without sticks). 15 of 15 checks passed: hand-back without a mode request, PX4 stayed in Hold for 8 s with the node quiet, re-engaged on Offboard, Hold after the target feed was cut, re-engaged a third time.

| Engagement | Start offset | Back within 0.25 after | Tracked samples inside 0.4 after that | Worst |
|---|---|---|---|---|
| 1 (node's own start) | 0.57 | 1.25 s | 303 of 303 | 0.337 |
| 2 (after 7 s in Hold, target walked on) | 0.70 | 2.40 s | 339 of 339 | 0.338 |
| 3 (after the feed cut) | 0.01 | 0.15 s | 433 of 433 | 0.176 |
- With `standby = false` (the default in `sim.conf`) the behaviour is unchanged: 6 of 6 kill tests passed after the change.
- Following a person who walks away needs forward motion (`forward_enabled`, the slow-follow stage); today the node only turns.

## Phase 3: project world, parameters, one start command (passed 2026-12-03)

### Start and stop
```bash
bash /mnt/g/DroneProject/sim/gazebo/run_sim.sh             # window; add --headless for none
bash /mnt/g/DroneProject/sim/gazebo/stop_sim.sh            # from another terminal, after Ctrl-C in pxh>
```
`run_sim.sh` sets the phase 1 variables, starts Gazebo with `sim/gazebo/worlds/shirt_lawn.sdf`, opens the window once the world runs, starts PX4 with the camera quad attached to that world (`PX4_GZ_STANDALONE=1`), applies `sim/gazebo/params/sitl.params`, and starts the QGroundControl link from phase 2. Result on 2026-12-03: world `shirt_lawn` loaded, quad spawned, "Ready for takeoff!", QGroundControl link up, real-time factor 1.000 with both figures walking.
- **Why Gazebo is started by the script:** PX4's launcher sources `rootfs/gz_env.sh`, which resets `PX4_GZ_WORLDS` to PX4's own worlds folder, so it can't be pointed at the project's folder. The script sources the same file itself (for PX4's model, plugin and server-config paths), adds `sim/gazebo/models` to `GZ_SIM_RESOURCE_PATH`, starts Gazebo, and PX4 attaches.
- **Window crash:** once, the Gazebo window aborted when started together with the server; the script now opens it after the world is running. Window output goes to `/tmp/run_sim_gui.log`.
- **Harmless warnings** at spawn: `XML Element[gz_frame_id], child of element[sensor], not defined in SDF` (PX4's models), and `Cruise speed has been constrained by max speed` (from the 3 m/s cap).

### The world (`sim/gazebo/make_world.py` writes it)
```bash
python -I sim/gazebo/make_world.py      # Windows or WSL; regenerates the world and the figure models
```
- Based on PX4's `lawn.sdf` (physics, lights, flat ground, Zurich coordinates) with the grid off.
- **Target** `target_blue`: walks an arc of radius 9 m around the take-off point, from -35° to +35° and back, 1.0 m/s, loop 24.0 s.
- **Crosser** `crosser_green`: walks x = 4.5 m from y = -7 to +7 m and back, 1.3 m/s, starting 3 s late, loop 23.5 s. It passes between the drone and the target.
- **Hiding box** 0.8 x 1.2 x 2 m at (6.5, 2.5): hides the target for about 1.8 s, twice per lap, seen from a 2.5 m hover at the origin (computed with `tools/actor_truth.py`). Moved in phase 5: the first box (0.8 x 1.6 m at 6.5, 4.0) sat at the end of the arc and hid the target for 4.2 s per lap, longer than the node's 3 s timeout (a camera frame at sim time 129.8 s had shown only the box where the target's computed position was). A second box at (14, -3).
- The drone takes off at the origin facing +x, so both figures are in front of its camera.
- **Figures:** the Gazebo Fuel model "actor" by Mingfei (https://fuel.gazebosim.org/1.0/Mingfei/models/actor, Creative Commons Attribution 4.0, 11.2 MB), downloaded 2026-12-03 to `sources/downloads/gazebo_fuel/actor/` (not in git). It is coloured by plain material colours, no textures. The target copy has the "sweater-green" colour changed to royal blue (sRGB 65, 105, 225; linear 0.053 0.141 0.753); the crosser copy is unchanged. Generated into `sim/gazebo/models/` (not in git).
- **Its jeans are dark blue,** so a colour check must sample the torso, not the whole figure. The same applies to real jeans.
- **Gazebo smooths actor motion** between waypoints (it eased in and out of the crosser's 14 m legs, up to about 57 px off a straight-line timing). The script therefore writes a waypoint every 0.25 m (230 in all).

### True positions
```bash
GZ_PARTITION=px4sim python3 -I tools/gz_poses.py shirt_lawn 10              # the drone (any model) from Gazebo
python3 -I tools/actor_truth.py sim/gazebo/worlds/shirt_lawn.sdf <sim time>  # the figures
```
- Gazebo Harmonic publishes model poses on `/world/shirt_lawn/pose/info` (the drone appears there), but **not actor poses**: actors are positioned from their script and the clock wherever they are drawn. `tools/actor_truth.py` computes the same from the world file at a given simulation time, and projects it into the camera.
- **Checked against the camera:** over 9 frames at sim times 15.0-19.0 s (drone on the ground), the computed positions matched the centres of the royal-blue and green tops within 1-3 px horizontally for both figures. The phase 5 controller will use this as the scripted target.

### Parameters (`sim/gazebo/params/sitl.params`)
Names and option values checked in PX4 v1.18.0's `parameters.xml`. Applied through PX4's `PX4_PARAM_<name>` environment variables, which its SITL start script turns into `param set`. All eight read back with the set values:

| Parameter | Set | v1.18 default | Meaning |
|---|---|---|---|
| `COM_OF_LOSS_T` | 1.0 s | 1.0 | Offboard declared lost this long after setpoints stop |
| `COM_OBL_RC_ACT` | 5 | 0 (Position) | Offboard loss action: Hold |
| `COM_RCL_EXCEPT` | 4 | 0 | Offboard allowed without manual control (simulation only) |
| `GF_MAX_HOR_DIST` | 40 m | 0 (off) | Geofence radius from home |
| `GF_MAX_VER_DIST` | 20 m | 0 (off) | Geofence height |
| `GF_ACTION` | 3 | 2 (Hold) | Geofence breach: Return |
| `MPC_XY_VEL_MAX` | 3.0 m/s | 12 | Horizontal speed limit behind the node's 1.5 m/s cap |
| `MPC_YAWRAUTO_MAX` | 45 °/s | 60 | Yaw rate limit in autonomous modes |
- PX4's SITL start script itself changes some defaults: `COM_RC_IN_MODE` 1 (MAVLink only), `SDLOG_MODE` 1 (log from boot until disarm). `NAV_DLL_ACT` reads 2 in this simulation though the metadata default is 0.
- PX4 saves these into `rootfs/parameters.bson`, so they also stay in force for a plain `make px4_sitl` run afterwards.

### Camera view from the hover
- At 2.5 m, the figures at 4.5-9 m appear near the horizon line of the level camera.
- **A propeller blade shows in the frame:** the stock x500's front rotor passes through the top-right of the camera view (a dark triangle). A detector should not be confused by it; note it if it is.

## Phase 4: MAVSDK, the C++ node skeleton and offboard safety (passed 2026-12-03)

### MAVSDK without sudo
- **Version:** MAVSDK v4.3.0, `libmavsdk-dev_4.3.0_ubuntu24.04_amd64.deb` (70,544,850 bytes) from the official GitHub release (mavlink/MAVSDK, published 2026-11-27). SHA-256 `b3292555265b77f63bf83e9a3806b5045e5b0c762ab8e142e9486d9dc25e4047` matches the release's published digest. Kept in `sources/downloads/mavsdk/` (not in git). The package lists no dependencies.
- **Unpacked, not installed** (installing a .deb needs the sudo password):
```bash
mkdir -p ~/opt/mavsdk && dpkg-deb -x /mnt/g/DroneProject/sources/downloads/mavsdk/libmavsdk-dev_4.3.0_ubuntu24.04_amd64.deb ~/opt/mavsdk
cd ~/opt/mavsdk/usr/lib && ln -sf libmavsdk.so.4.3.0 libmavsdk.so.4 && ln -sf libmavsdk.so.4 libmavsdk.so
```
  The package ships only `libmavsdk.so.4.3.0`; the two links stand in for what `ldconfig` would make. CMake finds it with `-DCMAKE_PREFIX_PATH=$HOME/opt/mavsdk/usr`, and the built program finds the library at run time without further settings.
- MAVSDK 4 API used: `Mavsdk{Mavsdk::Configuration{ComponentType::CompanionComputer}}`, `add_any_connection("udpin://0.0.0.0:14540")`, `first_autopilot(timeout)`, `Offboard::set_velocity_body` (forward, right, down, yaw rate; yaw rate positive = clockwise).
- OpenCV 4.6 is already installed (from PX4's setup); no unit-test library is, so the tests use a small built-in harness.

### Build and test
```bash
cmake -S /mnt/g/DroneProject/node -B ~/build/shirt_node -G Ninja -DCMAKE_PREFIX_PATH=$HOME/opt/mavsdk/usr
cmake --build ~/build/shirt_node
~/build/shirt_node/node_tests          # or: cd ~/build/shirt_node && ctest
```
- Builds with no warnings under `-Wall -Wextra -Wpedantic` (g++ 13.3). Unit tests: 18 tests, 455 checks, all pass (controller signs, gain, deadband, caps, filter; lost-target timers; state machine including pilot takeover and link loss; config parsing; sweep source).

### Running the node against the simulation
```bash
bash /mnt/g/DroneProject/sim/gazebo/run_sim.sh                       # terminal 1
~/build/shirt_node/shirt_node /mnt/g/DroneProject/node/config/sim.conf dropouts=20:0.3,35:1.5,50:5   # terminal 2
python3 -P /mnt/g/DroneProject/tools/plot_run.py /tmp/node_logs/run_<stamp>.csv out.png
```
- `sim.conf` has the simulation-only `auto_takeoff = true` and `start_offboard = true`; the node arms, takes off to 2.5 m and requests Offboard. On the real drone both stay false and the pilot does this from the radio. Any setting can be overridden on the command line as `key=value`.
- Phase 4 has no detector: a scripted "sweep" target moves left and right (±0.4 of half the frame, 12 s period), with scheduled dropouts.
- **Result:** 0.3 s dropout: lost, recovered. 1.5 s: lost, holding, recovered. 5 s: lost, holding, stopped at 3.0 s. The yaw command followed the sweep and peaked at 13.8°/s (cap 30). Loop timing on the PC: median 50.0 ms, 99th percentile 50.2 ms, worst 50.5 ms (20 Hz).

### Safety finding: MAVSDK keeps sending setpoints
- The first run's 3 s stop did not reach PX4: two seconds later PX4 was still in Offboard. MAVSDK's Offboard plugin re-sends the last setpoint by itself until told to stop, so simply not calling it does not go quiet.
- Fix in `node/src/link/px4_link.cpp`:
  - target lost 3 s → the node asks PX4 for Hold (`Offboard::stop`), then destroys the Offboard plugin;
  - pilot took over or link lost → it only destroys the plugin, with no mode request, so the pilot's choice stands;
  - `on_lost_stop = silent` → plugin destroyed with no Hold request, to test PX4's own failsafe.
- **After the fix:** silent stop → PX4 "Failsafe activated", Hold. Hold stop → PX4 in Hold with no failsafe. Pilot takeover (mode switched to Hold with `px4-commander mode auto:loiter` while the node flew) → the node stopped within one 50 ms loop, sent no mode request, exited; PX4 stayed in Hold.

### Kill tests
```bash
bash /mnt/g/DroneProject/node/tests/kill_test.sh 10      # simulation running; results in /tmp/kill_tests.csv
```
| Signal | What it stands for | Runs | PX4 4 s later |
|---|---|---|---|
| INT (Ctrl-C) | Clean stop: the node asks for Hold | 4 | Hold, armed, 2.17-2.26 m, no failsafe |
| KILL | Node dies with no warning | 3 | Hold, armed, 2.22-2.23 m, failsafe ("Connection to mission computer lost", "Failsafe activated") |
| STOP | Node frozen mid-loop | 3 | Hold, armed, 2.15-2.23 m, failsafe |
- **10 of 10 passed** on 2026-12-03 (pass: Hold, armed, above 1.5 m).
- Not tested: cutting the network path (needs firewall rules, which need sudo); the frozen-node test covers setpoints stopping while the process lives. QGroundControl's display of each event was not checked; PX4's own messages were.
- **Height creep:** with velocity setpoints (down speed 0), each Offboard session lost a few centimetres of height (2.27 m to 2.15 m over the tests). Phase 5 can hold height with a position setpoint for the vertical axis.

## Phase 5: scripted target, controller only (2026-12-03)

### The truth bridge
```bash
GZ_PARTITION=px4sim python3 -I /mnt/g/DroneProject/tools/truth_bridge.py --no-occlusion     # terminal 2, beside run_sim.sh
~/build/shirt_node/shirt_node /mnt/g/DroneProject/node/config/sim.conf source=udp run_s=125  # terminal 3
```
- Stands in for the detector. On each Gazebo pose message it reads the drone's position and attitude (`/world/shirt_lawn/pose/info`), computes the target's position from its script at that simulation time, projects the torso (1.2 m), head (1.75 m) and feet into the camera with the full attitude, and sends `<sim time> <seen> <u> <v> <box height>` over UDP to 127.0.0.1:15550 at up to 30 Hz.
- `seen` is 0 outside the image, behind the camera, behind a box in the world (unless `--no-occlusion`; the test uses the torso centre), or in a `--hide` window. Faults: `--hide start:length,...`, `--noise <px>`, `--jump start:length,... --jump-px <px>`.
- **Checked against the camera:** with the drone on the ground, bridge and blue-top centre agreed within 2-4 px; hovering at 2.5 m and turned 81°, within 1-7 px (time-matched frames).
- The node's `udp` source keeps the newest line and treats anything older than 0.3 s as "not seen", so a stopped bridge leads to the lost-target timers.

### Height hold
- The node now sends a vertical speed with its velocity setpoints: 0.8 m/s per metre of error from 2.5 m, capped at 0.5 m/s, 5 cm deadband (`hold_altitude`, `hold_alt_m`, `alt_gain`, `max_vertical_m_s`). The phase 4 creep is gone: 2.50 m after a 60 s run; 2.45-2.48 m at the end of the fault runs.

### Scoring
```bash
python3 -I /mnt/g/DroneProject/tools/score_runs.py --min-s 120 /tmp/node_logs/run_*.csv
bash /mnt/g/DroneProject/node/tests/track_test.sh 10 125      # 10 runs of 125 s, then the table
```
- Pass: from lock-on (the target first inside the band), at least 120 s with |offset| ≤ 0.4 of half the image width (the central 40% of the frame), no losses, never stopped. Lock-on time is reported separately.
- Unit tests now 22 tests, 475 checks (altitude hold, UDP parsing and staleness added).

### First set (yaw gain 40 deg/s per unit, filter 0.3 s): 9 of 10
- Tracking: mean offset 0.165-0.174, 95th percentile 0.205-0.211, no losses, every run 123.5-125 s.
- Run 8 failed at 0.404: the worst moment was 0.45 s after Offboard started, with the target already at 0.37 when the filter (starting from zero) let it drift out. After the first 5 s the worst offset in every run was 0.211.
- Change: yaw gain 50, filter 0.2 s, then the 10 runs repeated from scratch.

### Second set: broken by Gazebo memory, not counted
- Runs 1-3 passed (95th percentile 0.175), then the node reported "link to PX4 lost" and later runs never tracked. The Gazebo window process (`gz sim -g`) had grown to 26.9 GB in 40 minutes and the server to 4.6 GB, using all of WSL's 32 GB and 8 GB of swap.
- Fix for long sets: `run_sim.sh --headless` (no window), simulation restarted. Logged during the third set: the server still grew, from 981 MB to 4,022 MB over 22 minutes (about 135 MB a minute), with 27 GB left at the end. Cause found afterwards (below): the server now draws in software and stays flat.

### Third set (gain 50, filter 0.2 s, headless): 10 of 10 with the acquired-target window, 9 of 10 strict
| | Value over 10 runs of 125 s |
|---|---|
| Mean offset | 0.144-0.149 |
| 95th percentile | 0.174-0.176 |
| Losses, stops | none |
| Lock-on (first within 0.25) | 0.0-1.8 s after Offboard |
| Worst after lock-on (0.25 rule) | 0.249 (the entry point itself; steady peaks about 0.176) |
| Strict rule (window from the first sample inside 0.4) | 9 of 10: run 8 reached 0.409, 0.3 s after Offboard |
- **Why the strict rule fails once per set:** when Offboard starts with the target already near the band edge and moving outward, the yaw command reaches 16°/s within 0.5 s, but PX4 limits yaw acceleration in this mode (`MPC_YAWRAUTO_ACC` 20°/s²), so the target drifts out for about 0.3 s. The node cannot remove that; only PX4's yaw acceleration could, and the real drone has the same limit.
- **Same rule on the first set (gain 40):** 10 of 10.
- **Pass rule used:** the window starts when the target is first within 0.25 of centre (`score_runs.py --lock-band 0.25`), then 120 s with every sample inside 0.4. Proposed, for the owner to accept or tighten.

### Gazebo memory growth: cause and fix
- **Cause: drawing through WSL's D3D12 graphics driver (Mesa `d3d12`).** Memory grows in whichever Gazebo process draws through it, faster the more is drawn. It matches the open Gazebo issue gz-sim #2873 ("Gazebo Harmonic WSLg memory leak", from 2025-04-23): NVIDIA cards under WSLg, the window process growing with scene content, an empty world nearly flat, software drawing flat. A 2026-10-03 comment there, on an RTX 5060 laptop with Ubuntu 24.04 and Mesa 25.2.8, measured it as d3d12-only, still present on Mesa 26.2.3, and found no other hardware-drawn route under WSLg (zink/dzn fails without DRI2/DRI3). Not fixed upstream as of 2026-12-03.
- **Local test** (Gazebo server only, no PX4, no window; 2 minutes after a 30 s warm-up; scratchpad scripts):

| Server test | Growth | Real-time factor |
|---|---|---|
| Walking figures + 1280 x 960 camera, GPU (d3d12) | 105 MB/min | 1.000 |
| Same, software (llvmpipe) | 0.8 MB/min | 0.999 |
| Camera only (no figures), GPU | 30 MB/min | 0.999 |
| Walking figures, no camera, GPU | 0 | 1.000 |
- **Fix in `run_sim.sh`:** the server (physics and the drone's camera) now draws in software (`GALLIUM_DRIVER=llvmpipe LIBGL_ALWAYS_SOFTWARE=1`); `--server-gpu` restores GPU drawing. The window still draws on the RTX card and still leaks, so open it only to watch, or use `--headless`.
- **Checked with PX4:** a 180 s tracking flight, headless, server in software: server memory 1,234 → 1,235 MB over 2.5 minutes (was about 135 MB/min), real-time factor 1.001, the run passed (mean offset 0.143, worst 0.177 after lock-on), camera frame correct. Cost: the server used about 5.5 of the PC's 32 threads (548% CPU). Watch for CPU contention once the detector runs on the PC (phase 6).

### Faults (gain 50, filter 0.2 s; `node/tests/fault_test.sh`)
| Fault | Node | Result |
|---|---|---|
| Hidden 0.5 s | lost → tracking | Recovered |
| Hidden 2 s | lost → holding → tracking | Recovered |
| Hidden 5 s | lost → holding → stopped at 3.0 s; asked for Hold | PX4 Hold at 2.47 m |
| 10 px noise (1 σ) all run, 200 px jump for 1 s | tracking throughout | Worst offset 0.36, no losses |
| Box occlusion (first box) | lost → holding → stopped | Hidden longer than 3 s; PX4 Hold at 2.48 m. Led to moving the box |
- The noise run started with the target out of view (the drone still faced where the last run left it); the node held for 2.9 s until the target walked into view, then locked on.

### Starting the simulation from a script
- Started without a terminal (a background job), PX4's shell read end-of-file in a loop and wrote its prompt endlessly: 150 MB of log in seconds (2026-12-03). `run_sim.sh` now gives PX4 an input that never ends when it has no terminal; checked: 6 KB of log after start-up.

### Harmless messages
- `LED: open /dev/led0 failed (22)`: no LED in simulation.
- `MAVLink only on localhost`: PX4's built-in links don't broadcast; the extra link in phase 2 reaches QGroundControl.

## Phase 6: camera, detector, tracker, identity check and lock in the loop (2026-12-05)

### What was built
- **The node's vision pipeline** (`node/src/vision/`, `source = vision`; every setting is listed in `pipeline.hpp` and set in `node/config/sim.conf`). It runs in its own thread: frame, then detector, tracker, identity check, lock-and-remember, then the locked person's box goes to the 20 Hz control loop.
  - **Frame sources:** Gazebo's camera through Gazebo's C++ transport library, or a video file (`vision_replay`, for offline checks and the Pi). The network source (phase 8) and the Pi camera come later; the rest of the pipeline does not change.
  - **Detector:** YOLO11n through NCNN in C++ (the Ultralytics NCNN export; the same letterbox as Ultralytics, checked on the Pi to give the same score and box). `detector = truth` uses the true boxes instead, for when a detector misses Gazebo's figures (not needed: see below).
  - **Tracker:** ByteTrack-style (`tracker.cpp`): a Kalman filter on each box, confident boxes matched first, weak boxes second, a lost track kept for 3 s (the node's `lost_stop_s`) and taken back when the person reappears near where they were going or where they were last seen.
  - **Identity check, three modes, all answering target / not target / can't tell:** `truth` (the figure's true name and which way it faces: front within 60° clear, side on to 110° weaker, back beyond that can't tell, as in `docs/DATA_QUALITY_SPEC.md` point 8); `colour` (share of strongly coloured upper-torso pixels near royal blue: a match is weak evidence, another colour strong evidence against); `classifier` (the shirt classifier through NCNN).
  - **Lock and remember** (`lock.cpp`): the evidence score from SIM_PLAN phase 6, lock on at +4 with no rival above +2, keep the lock through "can't tell", drop at -3 or when the track is gone.
  - **Logs:** the node's CSV now fills the frame, box, track, evidence and true-position columns; a second file, `run_<stamp>_vision.csv`, holds every processed frame's tracks, identity answers, lock events and every figure's true box.
  - **Recording:** `record_video = path.avi` keeps the processed frames raw; `tools/overlay_run.py` draws the boxes afterwards from the vision log.
- **The phase 6 world** `sim/gazebo/worlds/shirt_turns.sdf` (`make_world.py`): the phase 5 arc, crosser and boxes, but at each end of the arc the target walks 2.5 m toward the drone, stands facing it 3 s, turns its back, walks back out and stands 8 s: about 11 s with its back to the camera, twice per 61.5 s lap. The phase 5 world is unchanged.
- **Truth for every figure:** `tools/truth_bridge.py` also sends each figure's true box, which way it faces, its distance and how much of it a nearer figure covers (UDP 15551).
- **Tests and scoring:** `node/tests/vision_test.sh` (N two-minute runs), `node/tests/vision_fault_test.sh` (camera blind for 0.5, 2 and 5 s), `kill_test.sh` now passes node settings through; `tools/score_vision.py` scores against the truth (detector check, centring, wrong frames, switches, crossings, back views held, gaps, box error, latency).
- **Unit tests:** 41 tests, 549 checks, including a person hidden 2 s, two people crossing, a half box, the evidence cap and the lock rules (`node/tests/test_main.cpp`).
- **Simulation only:** the node acts as the ground station (`component=groundstation`): PX4 v1.18 will not arm without one, and the node now retries arming for 10 s while PX4 notices it. It requests Offboard only once the vision lock sees the target (`offboard_needs_lock`), as a pilot would switch only with the target in view.

### The detector finds Gazebo's figures
- Hover at 2.5 m at the origin, 80 s, YOLO11n at 320 px on the PC (median 11.7 ms per frame, about 28.5 frames a second processed out of the camera's 30):

  | Figure | Box height | Frames | Box overlap 0.5 or more | 0.3 or more |
  |---|---|---|---|---|
  | Target | 100-160 px | 1,724 | 93.4% | 94.3% |
  | Target | over 160 px | 372 | 99.2% | 100% |
  | Crosser | over 160 px | 1,531 | 97.4% | 99.7% |

  12 track boxes on no figure in 2,282 frames. The stock detector sees the figures, so ground-truth boxes are not needed.
- Colour identity on the same hover: the target's top was called target in 99.6% of its frames; the crosser was called not target in 84% and target in 1.4% (22 frames, mostly while it overlapped the target).

### Faults found and fixed on the way
- **The vision source was overridden by the phase 4 sweep target** in the main loop, so the first flight followed a scripted sine wave (its "worst offset 0.40" was the sweep's amplitude). Fixed; the sweep now runs only with `source = sweep`.
- **Evidence grew without bound:** at 30 frames a second the evidence score reached hundreds, so when a track picked up the wrong person at a crossing the lock took 7.5 s of "not target" answers to drop. The score is now kept within ±8 (`evidence_cap`): lock-on and drop take the same few clear frames at any frame rate.
- **A partial box shrank a track to nothing:** the tracker extrapolated the box's size, so one half-height box sent the predicted box to 6 px; the person's next boxes then started a new track and the lock waited 3 s on the dead one. Box size is now a random walk, never extrapolated, and a lost track can also take a box where it was last seen.
- **Identity swap at a crossing:** with the nearer crosser covering the target, the target's track took the crosser's box. Matching now weights overlap by how alike the box heights are, and very different heights never match.
- **The hiding box hid the target from the detector for about 3 s** (up to 3.4 s, longer than the 3 s timeout), against the planned 2 s: the detector loses a partly hidden person well before the torso point that the truth uses is covered. In `shirt_turns` only, the box is now 0.7 m across instead of 1.2 m.
- **A fresh node went straight into the lost-target timers:** each test run starts a new node, which requested Offboard before it had locked on, and six of the first ten runs stopped 3 s later. In simulation the node now requests Offboard only once it has a lock that sees the target.
- **Weak boxes were thrown away beside the hiding box:** with the 0.7 m box, four of ten runs still lost the target for 3.1-3.6 s. While the target was half hidden the detector kept giving a weak box (score 0.1-0.5) for about 1.5 s of each gap, but the tracker used weak boxes only for tracks not yet marked lost. A track lost for under 3 s may now take back a weak box that overlaps where it was (`weak_regain_s`).
- Before this fix, the 10-run set (colour identity) passed 6 of 10; all four failures were gaps behind the hiding box. Results below are after all fixes.

### Detector in the loop, 2 minutes, colour identity: 10 of 10
`bash node/tests/vision_test.sh 10 125 identity=colour`, scored by `tools/score_vision.py` (window from the first moment within 0.25 of centre, and again after any gap of 1 s or more):

| | Result over 10 runs |
|---|---|
| Runs passed (2 minutes, never stopped, every tracked sample within 0.4) | **10 of 10** |
| Worst offset after lock-on, each run | 0.24-0.25 |
| Mean offset | 0.07-0.08 |
| Switches (1 s or more locked on the crosser) | **0** |
| Crossings with the lock still on the same track afterwards | 99 of 106 |
| Back views (8 s or more facing away) held on the same track | 38 of 40 |
| Gaps in seeing the target re-found within 3 s | 240 of 241 |
| Locked box centre to true box centre, median | 5-6 px |
| Frame arrival to command sent, median / 95th percentile | 30-36 ms / 180-196 ms |
| Detector, median (PC, 4 threads, 320 px) | 8.9-10.3 ms |

- **What the 7 changed crossings were:** in 6 crossings the tracker briefly gave the target's track the crosser's box (the nearer figure covering the farther); the colour check answered "not target" within about half a second (10-18 frames), the lock dropped and re-locked on the target. That is the identity check catching a tracker swap; no run spent 1 s or more on the crosser.
- The two back views counted as not held changed track for the same reason (a crossing during the back view) or a re-lock after a drop; neither went to the crosser.

### Truth identity: the lock remembers through back views
`identity=truth`: the target's back answers "can't tell", side on only weakly, so the lock must hold through each 11 s back view on memory alone. Three complete 2-minute runs (one more was cut short when WSL stopped, see below): all passed, **12 of 12 back views held** on the same track, 31 of 32 crossings kept, no switches, worst offset 0.25, mean 0.08.

### Hiding: re-found before the 3 s timeout in 41 of 41
Across the 10 colour runs, from Offboard on: 41 gaps in which the truth had the target's torso behind the hiding box; all 41 re-found within 3 s (median 1.93 s, longest 2.47 s). The box (0.7 m across in `shirt_turns`) now hides the target from the detector for about the planned 2 s.

### Out of view (`node/tests/vision_fault_test.sh`)
Camera blind 0.5 s at 20 s, 2 s at 40 s and 5 s at 60 s after Offboard: lost then holding then tracking again for the first two; for the 5 s one, lost at 0.5 s into holding, stopped at 3.0 s, Hold requested, PX4 in Hold at 2.52 m. Pass.

### Killing the node with the camera pipeline running (`kill_test.sh 6 "" source=vision component=groundstation`)
Run with the Gazebo server drawing in software (see the stability note below; the test does not need smooth timing). 5 of 5 runs that reached Offboard passed: INT twice, KILL twice, STOP once; PX4 in Hold, armed, at 2.44-2.59 m 4 s after the signal. The sixth run never started Offboard: the target was out of view, so the node found no lock within 30 s and refused, as designed. In simulation PX4 later returns and lands because the node was also its ground station; on the real drone the node is a companion computer and the ground station is separate.

### Classifier smoke test (shirt classifier version 3.1, three classes, through NCNN)
Hover 45 s, 1,547 frames, about 1.65 people classified per frame: the identity step took 2.9 ms median (5.5 ms 95th percentile) on the PC. The Gazebo figures wear no shirt print, so "not target" is the right answer: the model gave it for most crops, and "target" for 1.0% of the crosser's crops and 5.2% of the blue figure's (mostly side views). Those briefly locked the blue figure several times, each dropped again by later "not target" answers. It runs; how well it recognises the real shirt is the vision track's business (real footage), not Gazebo's.

### Stability of this PC during the runs
- **12:58:** the PC stopped with a Windows bugcheck 0x1E (KMODE_EXCEPTION_NOT_HANDLED, access violation in kernel code; dump `C:\WINDOWS\Minidumps\120526-10312-01.dmp`, not analysed) during a 10-run set with the Gazebo server drawing on the AMD card. Which driver faulted is not known.
- **13:54:** WSL stopped and restarted on its own during a truth-mode run (no Windows error logged). The run's log ended in zero bytes.
- **14:02:** the PC stopped again, bugcheck 0x119 (VIDEO_SCHEDULER_INTERNAL_ERROR, Windows' graphics scheduler; dump `C:\WINDOWS\Minidumps\120526-10375-01.dmp`), again with the Gazebo server drawing on the AMD card through WSL's D3D12 path, at the start of the kill test.
- Three failures in about an hour, all with Gazebo drawing on a card through WSL (the locally built Mesa 26.2.8 on the AMD RX 6700 XT); the same setup had run for hours on 2026-12-04 without one. The 0x119 code points at the graphics path; which driver is at fault is not proven (the dumps are not analysed). Until it is: run Gazebo with `--server-software` for tests that do not need steady timing, and expect real-time-factor dips with it.
- Drawing the Gazebo server in software instead gave real-time factors of 0.17, 1.00 and 0.03 (the dips recorded in phase 5), so the node's timers saw the world stall; card drawing held 1.00. The timed tests stayed on the card. Logs now go to `~/node_logs` in WSL, which survives a restart (`/tmp` does not).

### The pipeline on the Pi 4
- `vision_replay` on the Pi (C++, 4 threads) over the 80 s hover recording from Gazebo (2,282 frames of 1280 x 960), every frame processed, colour identity, INT8 ACIQ YOLO11n:

  | Input | Frames a second | Detector median (p95) | Tracker, colour check and lock |
  |---|---|---|---|
  | 320 px | 9.65 | 101 ms (115 ms) | 0.16 ms |
  | 416 px | 6.19 | 159 ms (175 ms) | 0.16 ms |

  Throttle flags 0x0, 52 °C at the end. The detector's time includes shrinking the 1280 x 960 frame. The tracker, colour check and lock cost almost nothing next to the detector; the classifier mode and MAVLink are not in these numbers.

## Phase 7: the Pi 4 on the bench and the detector benchmark (2026-12-04)

### Reaching the Pi
- Direct Ethernet cable from the Pi to the PC's 2.5 GbE port. The PC's side is fixed at 192.168.50.1; the Pi has a fixed 192.168.50.2 (NetworkManager, no gateway or DNS). Log in: `ssh drone@192.168.50.2`, or with the PC's key `ssh -i ~/.ssh/drone_pi drone@192.168.50.2`.
- Internet for the Pi: run `python -I tools/pi_proxy.py` on the PC. The Pi's apt, pip, git and curl use it. Web traffic only, so the Pi's clock does not sync; set it from the PC when it matters (`sudo date -s @<unix time>`).
- Installed on the Pi: MAVProxy 1.8.75 (`~/venvs/mavproxy`, command `mavproxy.py`), stress-ng, cmake, git, and a detector venv (`~/venvs/yolo`: torch 2.15 CPU, ultralytics 8.4.227, ncnn, pnnx, headless OpenCV 5.1; the desktop OpenCV build fails on Lite for lack of libGL).

### Serial port for the Pixhawk's TELEM2
- `raspi-config` serial console off and serial hardware on, plus `dtoverlay=disable-bt`, so the full UART is `/dev/serial0` → `/dev/ttyAMA0` on header pins 8 (TX) and 10 (RX). Bluetooth is off. User `drone` is in `dialout`. Originals kept as `/boot/firmware/*.before-uart`. Checked after a reboot: `/dev/serial0` present, no serial console.
- MAVProxy warns that ModemManager can grab Pixhawk USB connections (not the header UART). Removed on 2026-12-05.

### Node libraries on the Pi (2026-12-05)
- `tools/pi_bench/install_node_deps.sh`, run on the Pi with the proxy up; took 13 minutes, most of it the NCNN build.
- **Installed:**
  - from apt: OpenCV 4.6.0 and libcamera 0.5.2 development files, ninja and pkg-config;
  - MAVSDK 4.3.0, the same version as on the PC: `libmavsdk-dev_4.3.0_debian12_arm64.deb` from the official GitHub release, SHA-256 checked against the release's published digest, installed system-wide;
  - the NCNN C++ library, release 20261020 (the same as the Python package used in the benchmark): CPU only, shared library, in `/usr/local`.
- **Changed:** ModemManager purged; Wi-Fi country set to US (`raspi-config`; it also sets `cfg80211.ieee80211_regdom=US` on the kernel command line for the next boot). Wi-Fi now shows as "disconnected" rather than "unavailable"; no network is set up on it.
- **Check program:** `tools/pi_bench/deps_check/` links all four libraries, lists cameras, and runs a detector on one image from C++.
  - With the float YOLO11n at 416 px it gives the same person score (0.251) and box as Ultralytics in Python on the same frame, so its letterbox and input scaling match.
  - Inference time alone, one image repeated, 4 threads: INT8 ACIQ 78 ms at 320 px and 134 ms at 416 px; float 158 ms at 416 px. (The benchmark's medians of 91 and 151 ms for INT8 also include Python's preprocessing and postprocessing.)
  - MAVSDK reports its version as "0.0.0" from this package; the file name and package say 4.3.0.
  - libcamera finds 0 cameras, as expected with none fitted.
- **The node** (`node/`) builds on the Pi with the system MAVSDK, with no warnings, and its unit tests pass (27 tests, 506 checks). Build: `cmake -S node -B build/node -G Ninja && cmake --build build/node`.

### Power
- The first supply, a black 5.1 V USB-C supply with an inline on/off switch, sagged under load: 12 under-voltage warnings, and in a 60 s full-load test the CPU was held at 600 MHz within 2 s.
- An Apple 20 W USB-C adapter passed the same test: 1,500 MHz in 61 of 61 samples, no under-voltage. All results below are on it.
- The Pi now logs every change in its throttle flags to `/var/log/pi-power.log` (service `pi-power-watch`, script `tools/pi_bench/pi_power_watch.sh`) and shows a notice at login if any flag is set since boot.

### Detector benchmark
- Scripts in `tools/pi_bench/`: `run_bench.sh` exports the models to NCNN on the Pi and runs `bench_detector.py` once per model and size; `score_bench.py` scores detections against the reviewed labels.
- Video: the person stretch of the 2026-12-03 window video v2416, scaled to 720 x 1280 (portrait), 30 fps. 50 warm-up frames, then 1,000 frames, one at a time, people only, confidence 0.25, 4 threads. "Median" and "p95" are the time to detect one frame (preprocess, inference, postprocess); reading the video added a median 3.5 ms.
- Cooling fitted: not recorded yet.

| Model | Input | FPS | Median | p95 | Max | Peak temp | Lowest clock | Wearer found in the 31 labelled frames |
|---|---|---|---|---|---|---|---|---|
| YOLO11n | 320 | 9.2 | 107 ms | 121 ms | 180 ms | 53.0 °C | 1500 MHz | 26 (84%) |
| YOLO11n | 416 | 5.7 | 174 ms | 187 ms | 272 ms | 54.5 °C | 1500 MHz | 23 (74%) |
| YOLOv8n | 320 | 8.6 | 115 ms | 127 ms | 178 ms | 54.5 °C | 1500 MHz | 17 (55%) |
| YOLOv8n | 416 | 5.5 | 181 ms | 197 ms | 262 ms | 55.0 °C | 1500 MHz | 21 (68%) |

- **Gate (320 px: 5 FPS, 250 ms median, 400 ms p95): passed** by both models. Throttle flags stayed 0x0 in every run.
- No run boxed anything in the 32 labelled frames with nobody in view. The detection column is a small sample (31 frames) and only a rough guide; the labels came from the stock detector at 1280 px.
- This times the detector alone. The full loop will add camera capture, the tracker, the shirt classifier and MAVLink.

### Heat soak
- `tools/pi_bench/heat_soak.sh 20 5`: 20 minutes of stress-ng on all four cores, then 5 minutes of cool-down, a reading every 5 s.
- Temperature 37 °C at the start, 56 °C after 2 minutes, flat at 56-59 °C from then on (peak 58.9 °C at 12.6 minutes). The CPU held 1,500 MHz for the whole load and the throttle flags stayed 0x0. Cool-down: 42.8 °C after 1 minute, 37.4 °C after 5.
- Bench result only: inside the drone, with no airflow on the ground, it will run hotter.

## Phase 7 step 4: the Pi's speed in the simulation (2026-12-06)

### How the Pi's speed was imitated
- The node runs on the PC as in phase 6, with each detector result held back until 100 ms after its frame arrived (`vision_extra_delay_s = 0.1`). One frame is processed at a time, so it works at about 9.7 frames a second, the speed measured on the Pi. Everything else is the phase 6 test: `bash node/tests/vision_test.sh 10 125 identity=colour`, colour identity, the `shirt_turns` world, scored by `tools/score_vision.py`. A run passes if it lasts 2 minutes without the node stopping, and the offset stays within 0.4 after lock-on.

### The INT8 detector fails, the float one passes
| Detector (320 px) | Speed imitated | Flights passed | Why a flight failed |
|---|---|---|---|
| INT8, ACIQ calibration (`p320_mixaciq_int8`) | the Pi's: 100 ms delay | **2 of 10** | the node lost the target for 3 s beside the hiding box and stopped |
| INT8, same | full speed (no delay) | 1 of 5 | the same |
| INT8, detection threshold 0.02 (was 0.1), tracker low score 0.02, new-track score 0.4 | the Pi's | **0 of 5** | the same |
| **Float (`yolo11n_320`)** | the Pi's | **5 of 5** | none (longest gap 2.9 s) |

- **Cause: the INT8 model, not the speed.** In a failing run the target was in view and not covered at 22.0-23.5 s, and the INT8 detector gave no box at all (zero detections in the frame). With the float model the same flights pass at the same speed. The slower rate and the 100 ms delay do not matter for these tests.
- **A float detection head does not fix it** (`p320_mixaciq_int8head`: 88.1% recall against 87.3%); it runs as fast as plain INT8.
- **Offline comparison on recorded flights** (two Gazebo flights with float, raw video recorded with `record_video`, 266 s in all; `tools/compare_detectors.sh` replays the clips through any model and `tools/score_replay.py` scores the tracks against the recorded true boxes). Recall is the share of frames, with the target in view and not covered, where a track box lies on it:

  | Detector | Recall | Longest gap with no box on the target | Gaps over 3 s | Stray boxes per 1,000 frames |
  |---|---|---|---|---|
  | Float | 96.3% | 2.5 s | 0 | 1.8 |
  | Float, threshold 0.05 | 97.0% | 2.4 s | 0 | 1.8 |
  | INT8 | 87.3% | 4.0 s | 1 | 0.1 |
  | INT8, float head | 88.1% | 4.0 s | 1 | 1.5 |
  | INT8, threshold 0.05 | 91.4% | 3.2 s | 1 | 1.1 |
  | INT8, threshold 0.02 | 94.9% | 3.2 s | 1 | 1.5 |

  Lower thresholds raise INT8's recall to nearly float's, yet the live flights still failed (0 of 5): the misses cluster beside the hiding box, which this average does not weigh. The offline score is a quick filter, the live flights are the test.
- **Speed of the three on the Pi** (the node's vision pipeline, `vision_replay` in C++ on the Pi, 600 frames of a Gazebo hover recording, 4 threads, `tools/pi_bench/pipeline_speed.sh`):

  | Detector | Frames a second | Detector median (p95) |
  |---|---|---|
  | Float | 8.63 | 114.3 ms (124.5) |
  | INT8 | 9.69 | 101.5 ms (110.5) |
  | INT8, float head | 9.61 | 102.2 ms (112.2) |

  INT8 is only 12% faster in this pipeline, so the safer detector costs little speed. **Decision for now: the float model at 320 px.** INT8 stays an option if the Pi needs more spare CPU (video recording, for example); it would need calibration images that include half-hidden people and a live pass first.
- **The AI Camera's on-camera detector** can only run INT8, so it could share this weakness. Test it on the same footage before relying on it.

## Phase 8: the Pi in the loop (2026-12-06)

### How it is wired
- **On the Pi:** the node (`shirt_node`, `frame_source = network`) with the float YOLO11n at 320 px through NCNN, 3 detector threads, colour identity. It talks to PX4 over MAVLink (UDP 14540, `component=groundstation` in simulation) and listens for frames on TCP port 15560 and for the true boxes on UDP 15551.
- **On the PC (WSL):** Gazebo and PX4 as before, started with `run_sim.sh --headless --world shirt_turns --pi-host 192.168.50.2`, which adds a second MAVLink link from PX4 to the Pi (`px4-mavlink start -u 14558 -m onboard -t <Pi> -o 14540`). WSL reaches the Pi through Windows (0.35 ms round trip); the Pi's replies come back through the same mapping, with no Windows setting changed. `frame_sender` (`node/src/frame_sender.cpp`) sends the simulation camera's frames to the Pi, and `truth_bridge.py --figures-host 192.168.50.2` sends the true boxes for scoring.
- **The frame format** (`node/src/vision/frame_wire.hpp`): a 28-byte header (magic, size, sequence, the simulation clock) and the picture as raw I420 (what the Pi camera's own processor delivers), 1.84 MB a frame at 1280 x 960. The Pi converts a frame to BGR only when the pipeline takes it.
- **The test:** `bash node/tests/pi_loop_test.sh 10 125 identity=colour detector_threads=3` with `SENDER_ARGS="max_fps=15"`, run in WSL. It starts the sender, runs the node on the Pi over SSH for each flight (Windows' `ssh.exe`, since WSL has no key for the Pi), fetches the Pi's logs and scores them with `tools/score_vision.py`.

### What the frame feed costs the Pi
One-minute flights, float detector, same Pi:

| Detector threads | Frame feed | Frames a second processed | Detector median | Frame arrival to result, median (p95) |
|---|---|---|---|---|
| 4 | 30 fps | 5.06 | 196 ms | 212 ms (229) |
| 3 | 30 fps | 6.43 | 130 ms | 154 ms (244) |
| 4 | 15 fps | 6.90 | 140 ms | 176 ms (211) |
| **3** | **15 fps** | **7.67** | **124 ms** | **164 ms (194)** |

On the bench with no feed, the same detector runs 8.63 frames a second at 114 ms. Receiving 28-55 MB a second of frames over TCP takes memory bandwidth and processor time from the detector, which uses all four cores; leaving one core free and halving the feed gave back most of it. **A real camera should cost the Pi less than this network feed** (its frames go from the camera's processor into memory without the copies through the network stack), but that cannot be measured until a camera is fitted. The PC's side is light: converting a frame to I420 0.2 ms, sending it 13-17 ms.

### Result: 10 of 10
After the three fixes below, ten two-minute flights with the Pi doing all the thinking:

| | Result over 10 runs |
|---|---|
| Runs passed (2 minutes, never stopped, every tracked sample within 0.4 after lock-on) | **10 of 10** |
| Worst offset after lock-on, each run | 0.24-0.27 |
| Mean offset | 0.07-0.08 |
| Switches (1 s or more locked on the crosser) | **0** |
| Crossings with the lock still on the same track afterwards | 96 of 102 |
| Back views (8 s or more facing away) held on the same track | 34 of 40 |
| Gaps in seeing the target re-found within 3 s | 169 of 169 (longest 2.7 s) |
| Locked box to true box, median | 5-7 px |
| Frame arrival to command sent, median / 95th percentile | 234-251 ms / 314-341 ms |
| Detector on the Pi, median | 124-150 ms |

The Pi's throttle flags stayed 0x0 (read after the series, since its last boot) and its temperature was 47.7-48.7 °C at the end of each 25-minute series (the peak during flights was not logged). The latency sits close to the gate's 250 ms median and 400 ms 95th percentile (set for the detector alone on bench video): the 20 Hz command loop, the colour check and MAVLink over the network add to the detector's 125 ms.

### Three fixes this phase found
1. **Wrong locks dropped too slowly at the Pi's frame rate.** The evidence rule counts frames, so a handful of "not target" answers took about 1 s at 7.7 frames a second against 0.2 s at 30; two runs followed the crosser for 1.0-1.1 s. A frame's evidence now counts up to twice as much when frames are further apart than 1/30 s (`evidence_ref_hz`, `evidence_max_weight`): about 0.4 s at the Pi's rate, unchanged at 30 fps.
2. **The lock could stay on an empty track.** In one run the tracker lost the target and started a new track on the same person; the lock waited on the old, empty track until the node's 3 s timeout, with the target in plain view. When the locked track has no box, a new track that earns the lock-on score by itself now takes the lock; the empty track is not counted as a rival. A stranger still cannot take it (it gets negative evidence).
3. **Engaging with the target at the edge of the picture.** Each test flight starts where the last one left the drone; twice the node locked on with the target at the very left edge (offset -0.96) and the target left the view before Offboard was active (about 1.5 s). The simulation node now requests Offboard only with the locked target within 0.6 of the centre (`offboard_lock_band`).
- Before fix 3, the same test passed 8 of 10, the two failures being those 0 s starts; before fixes 1 and 2, 5 of 10 (3 timeouts, 2 switches).
- Unit tests: 46 tests, 567 checks.

### Phase 6 again after the lock changes (full speed on the PC, 2026-12-06)
The lock logic changed after phase 6 passed (frame-gap weighting, takeover of an empty track), so the phase 6 test was run again, float detector, `BUILD=~/build/shirt_node_p8 bash node/tests/vision_test.sh`:
- **Truth identity, 3 flights:** 3 of 3 passed, 12 of 12 back views held, 29 of 30 crossings kept, no switches, worst offset 0.25-0.26.
- **Colour identity, first set of 10:** 9 passed. The miss: the node engaged with the target 0.49 to the right of centre (the simulation's engage band was then 0.6); the yaw controller turned past it and overshot to -0.53 (limit 0.4) before settling, with no lock event involved. The controller's response to a large starting offset is under-damped; a small damping term is a tuning job for later (the target stays in view).
- **Colour identity, engage band 0.4** (`offboard_lock_band`, the same 0.4 as the pass limit; now the default): 9 of 10 flights passed and one never started: the drone, left holding from the last run, did not turn (it only turns in Offboard), so the target stayed outside the band and the node gave up after 30 s. One more flight made ten started flights: **10 of 10 passed**, no switches, worst offset 0.25-0.28, crossings kept 96 of 106, back views held 35 of 40, all 254 gaps in seeing the target re-found within 3 s (longest 2.8 s), locked box to true box 6-7 px.
- The 10 Pi-in-the-loop flights (phase 8) ran with the band at 0.6 and passed; their worst offsets were 0.24-0.27.

## Phase 8A: start-up fix and slow follow (2026-12-08)
Node build `~/build/shirt_node_f`. Every run below imitates the Pi on the PC: `vision_min_period_s=0.13 vision_extra_delay_s=0.2`, about 7.7 frames a second and about 230 ms from frame arrival to command (phase 8 measured 7.7 and 234-251 ms). The simulation ran with Gazebo's server drawing on the graphics card (the default); no crash this time.

### The start-up overshoot: cause and fix
The yaw loop steered on where the target was in a frame taken about a quarter of a second earlier; the drone kept turning meanwhile, so from a large offset it turned past the target. The node now keeps the last 3 s of PX4's heading, pitch and local position (`control/pose_history`, sampled every 20 Hz loop step from MAVSDK telemetry at 50 Hz attitude and 30 Hz position) and corrects each sighting by the turn made since its frame arrived (`turn_corrected_error_x`, exact for a still target). `turn_correction = true` (default); `camera_delay_s` adds the camera's own delay when it is known.

Test: `node/tests/startup_test.sh 12 12 ...` engages wherever the locked target is (`offboard_lock_band=0.95`), after a random 3-15 s wait so most starts are well off centre; `tools/score_startup.py` scores the first 10 s.

| Starts with the target 0.3 or more off centre | Before (8) | With the turn correction (7) |
|---|---|---|
| Overshoot to the far side, median / worst | 0.18 / 0.40 | 0.00 / 0.21 |
| Past 0.4 on the far side | 1 | 0 |
| Settled within 0.1 for 1 s | 7 of 8, median 7.0 s | 7 of 7, median 2.4 s |

### Slow follow: what the node does
- **Range** (`control/target_geometry`): the ground-plane range from the box's bottom row, the camera's height (PX4 local height plus 0.242 m) and the drone's pitch, checked against the range from the box height for a 1.8 m person (`person_height_m`). Within 35% of each other: the ground range is used. Further apart (part of the person hidden): no range that frame. Feet below the picture: the nearer of the height range and the ground seen at the bottom row, so that case can only back the drone off.
- **Follow controller** (`control/follow`, `forward_mode = range`): each range and bearing, with the drone's pose when the frame arrived, gives the target's position on the ground; a straight-line fit over 1.5 s gives its velocity. Forward speed = its speed along the view + 0.4 m/s per metre of distance error beyond a 0.5 m deadband, standoff 9 m, capped at 1.5 m/s forward and 0.5 m/s back, full forward speed only while the target is within 0.2 of centre and none beyond 0.6.
- **Simulation world** `shirt_follow` (`make_world.py`): the drone takes off to 5 m at the origin; the target stands 9 m ahead with its back turned for 6 s, then walks an 88 m loop (out 15 m at 1.0 m/s, stops 4 s, out 16 m at 1.2 m/s, 16 m to the left, 24 m back across, stops 4 s, back to the start; 103.8 s a lap). The crosser walks across the outbound leg; a 0.8 m box stands beside the left-hand leg. The simulation geofence is now 60 m (Stage 5's figure; `sitl.params`).
- **Test:** `node/tests/follow_test.sh 5 180 vision_min_period_s=0.13 vision_extra_delay_s=0.2`, with `run_sim.sh --headless --world shirt_follow` and `truth_bridge.py --world shirt_follow`. Each run flies back over the take-off point facing the course (`start_at_home`, simulation only), waits for the whole target to be in the picture and locked, then follows for 3 minutes. `tools/score_follow.py` scores it against the truth: the target's true distance (camera depth) is now in the vision log's truth column.

### Four problems found on the way
1. **Tipping the camera lost the target.** The first follow at the Pi's speed engaged with the target 13 m away and walking off: full forward speed at once tipped the drone's nose down, the person jumped about 150 px up the picture between two frames, and the tracker lost them (3 s, run stopped). Fixes: the forward command changes by at most 0.5 m/s² (`max_forward_accel_m_s2`), and the tracker shifts every track by the camera's own turn and tilt since the last frame before matching (`motion_comp`, using the same pose history). The next run stopped the same way without the tracker shift: each missed detection of the small (30 x 80 px) box eased the speed, the drone braked, the picture moved 50-70 px, and the tracker missed again.
2. **A person passing behind the target took the lock for 2.3 s.** The crosser, 17 m away against the target's 9.6 m, passed behind it; the two boxes merged for about half a second and the track slid onto the far figure, whose small torso mostly gave "can't tell". Fix: a ground position further from the target's fitted track than 1.5 m + 3 m/s times the time since the last accepted one is left out of the follow, and the lock is told to doubt the track (its evidence falls to 0 at most, so the next clear "not target" answers drop it). It did not fire in the final five runs.
3. **A run engaged with the person cut off by the bottom of the picture** (the target walking past 6 m from the hovering drone) and lost them in 1 s. The simulation node now engages only with the whole box inside the picture.
4. **A run never started:** the previous run had ended early and left the drone facing away from the course. Hence `start_at_home`. Also fixed: the simulation node read PX4's landed state before it had arrived and sent take-off to a drone already in the air (PX4 ignored it, but QGroundControl announced the mode changes); a height above 1 m now counts as flying.

### Result: 5 of 5
| | Each of 5 runs (3 minutes) |
|---|---|
| Result | 5 of 5 passed |
| Distance flown while tracking | 128-131 m |
| Target's true distance, median (min-max) | 9.7 m (6.1-12.8 m) |
| Frames with the target 6-12 m away | 97-98% |
| Range estimate against the truth, median error | 0.09-0.11 m |
| Frames with a range estimate | 100% |
| Worst offset after lock-on | 0.25-0.28 |
| Switches to another figure | 0 |
| Gaps in seeing the target re-found within 3 s | 49 of 49 |

The distance sits at 9.7 m against the 9 m standoff: the target walks at 1.0-1.2 m/s and the deadband is 0.5 m. The longest distance in every run (12.4-12.8 m) came at the same place: about 4.5 s after the target sets off again from its stop at 1.2 m/s, when the drone, held back by its 0.5 m/s² ramp, had only just reached its 1.5 m/s cap. Unit tests: 58 tests, 629 checks.

### What this does not cover
Wind; a target that runs (over 1.5 m/s); uneven ground (the ground-plane range assumes the ground under the person is level with the take-off point); the real camera's lens distortion, mounting angle and exposure; GPS position noise in PX4's local position (Gazebo's is near perfect). The real camera's `camera_fx`, `camera_cy` and `camera_pitch_deg` must be measured before Stage 5.

## Phase 10A, steps 1 to 3: Gazebo copies of Grass and trees and Pine Ridge (2026-12-08)

What was found on the way and why the copies are built this way: `wiki/references/drone-gazebo-scene-copies.md`. Everything made from the downloaded scenes (layouts, worlds, meshes, check results) is outside git; these commands rebuild it.

### Step 1: the layout (`sim/gazebo/scene_layout.py`)
```bash
# Windows (Git Bash), from the repo; Blender 5.3 without a window. One Blender at a time on this PC.
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --disable-autoexec sim/environments/grass_trees/scene.blend --python sim/gazebo/scene_layout.py -- --topdown
```
Writes `sim/environments/<scene>/layout.json`, and with `--topdown` a top-down picture `layout_top.png` (plus `layout_cut.png`, cut 1.2 m above the ground, for a flat scene). Nothing is saved to the scene. The pictures are rendered on 8 processor threads unless `--gpu` is given, so the graphics cards stay free for Gazebo.

| | Grass and trees | Pine Ridge |
|---|---|---|
| Set up as the renders do | composer `env_compose.grass_trees` (seed 3) | render density in the viewport (2 "Is Viewport" nodes replaced by `match_render`) |
| Ground | flat, one plane at 0.00 m (101 x 101 casts; 255 of them found no lawn, not looked into) | 107 x 123 casts 0.5 m apart, 6,177 on the terrain (35 x 43 m), 2.57 m of relief |
| Trees | 15 planted of 25 draws (10 draws pick `oaktree3`, which the composer skips); 14 in the ring, 1 inside the search box; the 5 birches are clumps of 3 trunks, so 25 trunks | 213, 4.6 to 18.7 m tall: 175 scattered on the terrain (154 in the search box), and 38 standing off it (a row of 35 to the north, the scatter's 3 template trees to the south-east); 213 trunks |
| Cylinders that enclose them | 187 (25 trunk, 162 crown) | 1,267 (230 trunk, 1,037 crown) |
| Trunk radius listed | 0.22 to 0.42 m | 0.18 to 0.47 m |
| Lowest branch | oaks 1.0 and 2.0 m, birches 1.5 m | 1.5 to 4.5 m (2.0 to 3.0 m for 164 of the 213) |
| Boxes | none | 999 grass clumps that rise 0.2 to 1.0 m (6,055 lower ones left out) |
| Standable cells (0.5 m) | 3,490 of 3,600 | 3,821 of 5,412 |
| Launch point (Blender x, y, z) | -0.25, -0.25, 0.00; 4 m of open air round it | 3.75, -19.75, 0.41; 3 m. It is at the south edge of the terrain: no spot inside the forest has more than 1.8 m |
| Time | 6 s; 172 s with the two pictures | 145 s with one picture (33 s of it the picture) |

### Step 2: the world (`sim/gazebo/make_world.py --layout`)
```bash
python -I sim/gazebo/make_world.py --layout grass_trees     # Windows or WSL; writes sim/gazebo/worlds/scene_grass_trees.sdf
python -I sim/gazebo/make_world.py --layout pine_ridge      # uses the scene's entry in SCENE_BUILD (grass boxes left out)
bash sim/gazebo/run_sim.sh --world scene_grass_trees --headless --server-software   # WSL; builds the world first if it is missing
```
- Gazebo's origin is the launch point, same axes as Blender. Blender position = Gazebo position + offset (`frame.offset` in the layout, also in `worlds/scene_<scene>.json`): Grass and trees (-0.25, -0.25, 0.00), Pine Ridge (3.75, -19.75, 0.41). The drone starts facing +x; in Pine Ridge that is along the forest's edge, with the forest on its left.
- Each shape is a plain cylinder or box collision in one static model. All shapes of a kind are drawn as one mesh (`sim/gazebo/models/scene_<scene>/meshes/things_*.obj`), in flat colours with 16-sided cylinders.
- Pine Ridge's ground is a mesh of the height grid (25,864 triangles). Where the Blender terrain ends, the mesh carries on at the height of the nearest real point, drawn grey, so nothing falls into a void. A drone without a camera, dropped at the origin, settled 9 cm lower and stayed (the launch height is the highest ground within 0.75 m of the point). The 38 trees off the terrain stand over that made-up ground or beyond the mesh, as they hang in the void in Blender.
- `--margin M` makes the collision shapes larger than the drawn ones; `--min-box H` leaves out boxes that rise less than H; `--crowns simple` gives one trunk and one crown cylinder per tree; `--figures` adds the lawn world's two walking figures about the launch point at ground height (both worlds load with it and a camera frame shows both figures; their paths are not fitted to the scene, which is step 6).

**How many shapes Gazebo carries at real time** (Pine Ridge, private Gazebo server with physics only: a drone without a camera, no PX4; 12 s each):

| World | Collision shapes | Real-time factor | Server, share of one thread | Memory |
|---|---|---|---|---|
| `shirt_lawn` | 2 boxes | 1.000 | 23% | 0.2 GB |
| Pine Ridge, every shape with its own visual | 2,297 | 0.934 | 107% | 1.5 GB |
| Pine Ridge, shapes drawn as one mesh per kind | 2,297 | 0.957 | 104% | 0.96 GB |
| The same without the 999 grass boxes | 1,298 | 1.000 | 63 to 69% | 0.64 GB |
| One trunk and one crown cylinder per tree, no grass boxes (measured with separate visuals) | 426 | 1.005 | 38% | 0.47 GB |

- The cost follows the number of collision shapes, not what is drawn. Pine Ridge is therefore built without its grass boxes (`SCENE_BUILD` in `make_world.py`); they stay in the layout. None of the 2,000 check points was solid in Blender because of grass alone, so the check result is the same with and without them.

### Step 3: the copy check (`tools/layout_check.py`)
```bash
# 1. Blender's side (Windows): 2,000 points, ground heights, trunks, a sweep for unlisted trunks, five camera poses
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --disable-autoexec sim/environments/grass_trees/scene.blend --python tools/layout_check.py
# 2. Gazebo's side (WSL): the shapes unlit in one colour per kind, a fixed camera at each pose, software drawing
python3 -I tools/layout_check.py grass_trees --gazebo
# 3. The score (Windows; WSL's python3 -I has no numpy)
python -I tools/layout_check.py grass_trees
```
Results and pictures go to `sim/environments/<scene>/check/` (`report.json`, `view_<n>_overlay.png`, `top_overlay.png`, `cut_overlay.png`). Stage 2 uses its own Gazebo partition (`layoutcheck`), so it runs beside a PX4 simulation without touching it; it took 4 to 6 s a scene. Stage 1 took 183 s for Grass and trees and 503 s for Pine Ridge (71 s of that the five rendered views, on 8 processor threads; `--trunks-only` repeats just the trunk part).

| Pass mark | Grass and trees | Pine Ridge |
|---|---|---|
| At most 1% of 2,000 points (0.5 to 6 m up, in the search box) solid in Blender but outside every collision shape | **0 (0.0%)**; 66 points were solid in Blender (one tree stands in the search box) | **7 (0.35%)**, all near trees; 379 points were solid in Blender |
| Ground height: under 0.1 m at the median, never over 0.3 m | **0.000 m** at all 2,000 | median **0.002 m**, 95th percentile 0.013 m, worst **0.052 m** |
| Each trunk within 0.2 m (rays across it at 0.7 m, circle fitted) | **25 of 25**, median 0.010 m, worst 0.016 m | **213 of 213**, median 0.044 m, worst 0.135 m |
| Sweep at 0.7 m for trunks the layout does not list | 153,664 spots, 59 inside a trunk, **0 unlisted** | 38,409 spots on the terrain, 93 inside a trunk, **0 unlisted** |
| Five camera poses, same in both tools: pixels where Blender shows a tree that lie under a shape in Gazebo's frame (95% asked; this number is the script's, the plan gives none) | **100%** at each of five | trees **100%** at each of five. The grass clumps left out of the world show in three of the views (1,450, 31 and 12,211 pixels at half the frame size); 84%, 29% and 62% of those pixels lie under a tree's shape |
| Not a pass mark: points free in Blender but inside a shape | 3.8% | 24.4% |
| Not a pass mark: points 1.5 to 2.5 m up that are outside every shape | 98.4% | 82.7% |

- "Solid in Blender" means a ray from the point meets rendered geometry within 0.3 m in one of 102 directions. Thin, sparse things can slip between the rays: no point was solid because of Pine Ridge's grass.
- The copies overstate on purpose: a crown is a stack of filled cylinders. In the five views, 12 to 53% of the shape pixels in Grass and trees and 28 to 57% in Pine Ridge have no tree behind them.
- Step 1's own mark (a top-down drawing of the layout over a top-down render shows each trunk within 0.2 m): `check/cut_overlay.png` shows all 25 trunk cross-sections inside their rings. The lawn renders black from straight above (its grass is upright cards), so the measured figure is the ray one above.

### Flights in the copies (`tools/scene_flight.sh`)
```bash
bash tools/scene_flight.sh grass_trees 40     # WSL: starts run_sim.sh --world scene_grass_trees --headless --server-software, flies, stops it
bash tools/scene_flight.sh pine_ridge 40
```
The script refuses to start while another simulation is up, waits for "Ready for takeoff", sets `NAV_DLL_ACT` to 0 (PX4 will not arm without a ground station), sends `commander takeoff`, measures for the given seconds with `tools/gz_rate.py`, sends `commander land`, waits for the disarm, puts `NAV_DLL_ACT` back, saves and runs `stop_sim.sh`. Its log is `~/node_logs/scene_<scene>_flight.log`.
- **`NAV_DLL_ACT` was left at 0 after these flights.** The script set it back to 2 and stopped PX4 at once, before PX4 had written the value to its parameter file, so the file kept 0 and the next simulation (another test series, started 18:49) loaded it. It was found within a minute by reading the parameter; that series' owner was told, and the parameter read 2 again at 18:50:48. With 0, PX4 arms without a ground station and does nothing on data-link loss. `sim/gazebo/params/sitl.params` now sets `NAV_DLL_ACT 2`, so `run_sim.sh` puts it back at every start whatever the parameter file holds (added the same evening by the session running that series). The script now runs `px4-param save`, waits 2 s and prints the value it reads back before stopping; that change has not been run yet.

| 2026-12-08, 18:33 to 18:38, server drawing in software | Grass and trees | Pine Ridge |
|---|---|---|
| World | 187 cylinders, ground plane | 1,267 cylinders, ground mesh (grass boxes left out) |
| "Ready for takeoff" after the start command | 20 s | 22 s |
| Takeoff | held 5.00 m (`MIS_TAKEOFF_ALT` was 5.0 in PX4's saved parameters, left from other tests) | held 5.01 m |
| Landing | landed and disarmed by itself, 0.01 m from the start height | the same |
| Real-time factor over the 40 s hover | **0.934** (lowest that Gazebo reported: 0.259) | **0.505** (lowest 0.090) |
| Camera frames received | 30.0 per simulated second, **28.0 per real second** | 30.0 per simulated second, **15.2 per real second** |
| Gazebo server | 6.7 processor threads, 1.24 GB | 10.8 threads, 1.64 GB |

- **What else was running:** no other simulation and no Blender. Three older Gazebo processes (`gz sim`, its server and its window, PIDs 302, 434 and 435, alive since WSL started nearly three days earlier, using up to about 2% of a thread each) were up throughout and may have affected the figures. A first Grass and trees flight made while Blender was rendering on 8 threads gave 0.688 and 20.7 frames per real second.
- **The camera sets the pace.** It always delivers 30 frames per simulated second, because the simulation waits for each frame. When drawing is slow, everything slows.
- **Pine Ridge does not hold real time with software drawing, and leaving out shapes does not fix it.** Physics alone holds 1.00 (table in step 2). With the camera drone sitting at the launch point in a private server (no PX4, 15 s each, the same quiet machine):

| World, camera drawing in software | Real-time factor | Frames per real second |
|---|---|---|
| `shirt_lawn` | 0.941 | not read |
| Grass and trees copy | 1.000 | 30.0 |
| Pine Ridge copy as built | 0.560 | 16.8 |
| Pine Ridge, shapes casting no shadows | 0.660 | 19.8 |
| Pine Ridge, shadows switched off in the world's scene block | 0.561 | 16.8 |
| Pine Ridge, one trunk and one crown cylinder per tree | 0.673 | 20.2 |

- **Not tried:** the server drawing on a graphics card (`--server-gpu`), which held real time for the lawn world but is the path this PC has crashed on (phase 6); a smaller or slower camera. Tests in Pine Ridge that depend on timing (steps 5 and 6) need one of those first.
- Not checked in flight: flying into a shape. The drone took off and landed at the launch point only.

### Notes for next time
- From Git Bash, `wsl ... /mnt/g/...` has its paths rewritten; set `MSYS_NO_PATHCONV=1` first.
- Walking figures do not appear in Gazebo's `scene/info` or `scene/graph` replies (they do not for `shirt_lawn` either); a camera frame is the way to see that they loaded.
- Not built: steps 4 to 7 (the other five scenes, routes and the route follower, figure paths on the standable map, flight played back in Blender). The exporter does not split merged meshes into loose parts or scan them by rays, which City and Desert Highway need.

### Phase 6 again with these changes (2026-12-08)
The turn correction, the tracker's camera-motion shift and the engage rule also change plain yaw tracking, so the phase 6 test was run again at full speed on the PC: `BUILD=~/build/shirt_node_f bash node/tests/vision_test.sh 10 125 identity=colour`, `shirt_turns`. **10 of 10 passed**: worst offset 0.25, mean 0.08, no switches, crossings kept 94 of 101, back views held 38 of 40, all 274 gaps re-found within 3 s (longest 2.5 s), locked box to true box 6 px, real-time factor 1.000 in every run.

**Software drawing cannot keep real time any more.** A first attempt with `run_sim.sh --server-software` (STATUS's advice after the crashes) ran at 0.69-0.79 of real time with the camera and the walking figures; Gazebo's server used about 6.7 threads. The node's timers run on the real clock, so a 2 s hide lasted about 2.9 s of real time and the first two flights stopped at the 3 s limit. The phase 5 note that software drawing keeps real time came before the camera feed and the detector. Use the default (drawing on the graphics card) for timed tests and check the real-time factor (vision log `stamp_s` against `rx_s`); it ran about 3 hours of tests on 2026-12-08 without a crash. The follow runs above ran at 0.994-1.000.

`run_sim.sh` now warns when it draws in software, and `--no-qgc` leaves out the link to QGroundControl, so long test sets do not have it announcing every arm and mode change aloud (the owner heard "armed", "disarmed" and "Offboard flight mode" over and over during the 2026-12-08 sets).

`NAV_DLL_ACT 2` (ground-station link loss: Return) is now in `sitl.params`: another session's temporary 0 had survived a PX4 restart in its parameter file.

## Phase 9, steps 1 to 3: the real Pixhawk on the bench (2026-12-08)

Done 21:35 to 21:50, and the flash 22:17 to 22:27, with the Pixhawk 6C Mini on the drone, connected to the PC by USB, **no battery connected**. Nothing was armed and no motor or actuator command was sent. Step 4 (the kill test) was not run.

### How the Pixhawk was reached
- Windows shows it as a USB serial device on COM3. QGroundControl v5.1.5 has that port open, so everything went through its MAVLink Console (Analyze, then MAVLink Console), which is the Pixhawk's own shell: `ver all`, `param show`, `param set`, `param save`, `mavlink status`, `reboot`.
- Twice a command typed straight after another one never reached the shell. Every value below was read back after it was set, and again after a reboot.
- Before any change: `param save /fs/microsd/params_before_phase9.bson` (1,836 bytes on the Pixhawk's SD card), and the list of changed parameters (`param show -c`) was read.

### Step 1: firmware. Found on v1.16.0, flashed to v1.18.0
- `ver all`: **PX4 Release 1.16.0** (git 6ea3539157ca358c70a515878b77077af7d4611d, built 2025-08-06), hardware PX4_FMU_V6C, NuttX 11.0.0. The simulation runs v1.18.0.
- **What QGroundControl installs:** its PX4 stable release. PX4's latest release on GitHub was v1.18.0 (published 2026-11-24) and the stable file for this board, `px4_fmu-v6c_default.px4`, carried the same date (both read just before the flash).
- **The flash (22:17 to 22:22):** Configure, Firmware, Flash with board "PX4 FMU v6C.x". QGroundControl answers "Now unplug your device and plug it back in to enter bootloader mode"; a replug made before Flash is pressed does not count. After the owner's replug it offered the PX4 stable release, and after Ok it downloaded the stable file and wrote it; the board came back by itself in about a minute.
- **Result:** `ver all` gives **PX4 Release 1.18.0**, branch stable, git 935addf1d6bec6e955b155494a52e7eb4b750eb3, which is the commit of the `v1.18.0` tag in the WSL source the simulation is built from; NuttX 12.12.0, built 2026-11-24.
- **Parameters carried over:** `param show -c` lists the same 95 changed parameters with the same values as before the flash (sensor calibration, radio, flight modes, kill switch, battery, motor outputs on AUX 1 to 4, and the settings below). Checked beforehand in the source: the names exist in both versions.
- **One default moved with the version:** `MPC_YAWRAUTO_MAX` read 60 on v1.18.0 (45 was v1.16's default), so it was set to 45 and saved. `GF_PREDICT`, which was at its default, no longer exists.
- Right after the reboot QGroundControl said it could not retrieve the full parameter list; a minute later its configuration pages loaded normally.

### Step 3: MAVLink on TELEM2 and the failsafe parameters (set on v1.16.0, read back the same on v1.18.0)
| Parameter | Before | Now | Note |
|---|---|---|---|
| `MAV_1_CONFIG` | 0 (off) | **102 (TELEM 2)** | Off by default in v1.16 and v1.18 (read in the source); needs a reboot |
| `MAV_1_MODE` | not there | 2 (Onboard) | Its default once the instance is on |
| `SER_TEL2_BAUD` | not there | 921600 | Its default for TELEM 2; the node's bench config uses the same |
| `COM_OF_LOSS_T` | 1.0 s | 1.0 s | Already the simulation's value |
| `COM_OBL_RC_ACT` | 0 (Position) | **5 (Hold)** | As in the simulation |
| `COM_RCL_EXCEPT` | 0 | 0 | The simulation's 4 is simulation-only |
| `GF_MAX_HOR_DIST` | 0 (off) | **40 m** (off again since 2026-12-19, the owner) | The value phases 4 to 8 were tested with; the simulation file has 60 since 2026-12-08 for slow follow |
| `GF_MAX_VER_DIST` | 0 (off) | **20 m** | As in the simulation |
| `GF_ACTION` | 2 (Hold) | 2 (Hold), **left** | The simulation uses 3 (Return). With Return, PX4 refuses to arm without a valid home ("Geofence RTL requires valid home", `geofenceCheck.cpp`, the same in v1.16.0 and v1.18.0), so no indoor arming, and a breach would climb to PX4's default return height. The owner decides |
| `MPC_XY_VEL_MAX` | 12 m/s | **3 m/s** | PX4 then lowered `MPC_XY_CRUISE` and `MPC_VEL_MANUAL` to 3 by itself |
| `MPC_YAWRAUTO_MAX` | 45 deg/s (v1.16's default) | **45 deg/s, set** after the flash | v1.18's default is 60 |
| `NAV_DLL_ACT` | 0 | 0, left | The simulation file sets 2 only as a guard for the simulator; with 2 PX4 will not arm without a ground station |
- Untouched and still as the owner set them: `NAV_RCL_ACT` 3 (Land), flight modes, radio mapping and kill switch, battery settings, motor outputs on AUX 1 to 4, sensor calibration.
- After the reboot, `mavlink status` shows instance 1 in Onboard mode on `/dev/ttyS3` at 921600, sending about 14,000 B/s and receiving 0 (on v1.18.0: 22,700 B/s, MAVLink 2, still receiving 0).
- After a second reboot all of the above read back the same.

### Step 2: the node's bench config and the serial link
- `node/config/bench.conf`: made from `sim.conf`, with the differing lines marked BENCH: `connection = serial:///dev/serial0:921600`, `component = companion`, `auto_takeoff` and `start_offboard` false, `standby = true`, `source = sweep` (no camera on the bench yet), logs on the Pi.
- On the Pi (the node as built there on 2026-12-06, in `~/node_src`): `./build/node/shirt_node node/config/bench.conf run_s=5` opened the port at 921600 and ended with "no autopilot on serial:///dev/serial0:921600 within 20 s".
- **The Pi is not wired to TELEM2.** A listener on the Pi's `/dev/ttyAMA0` got 0 bytes in 3 s at 921600 (and at 57600 and 115200) while PX4 was sending 14,000 B/s, and the Pixhawk's TELEM2 received 0 B/s while the node was sending. It needs three wires, as the build checklist says: TELEM2 TX to the Pi's RX (pin 10), TELEM2 RX to the Pi's TX (pin 8), ground to ground; the 5 V pin stays unconnected.

### Without the serial lead: the Pixhawk's USB port (checked in the source, not run)
- The owner has no JST-GH to 2.54 mm lead (2026-12-08). The Pi 4 can reach PX4 over the Pixhawk's USB-C port instead: PX4 starts MAVLink on its USB port (`/dev/ttyACM0` on the Pixhawk side; `rcS`, `cdcacm_autostart`), and the Pi sees it as `/dev/ttyACM0`, so the node runs with `node/config/bench.conf connection=serial:///dev/ttyACM0:57600` (the baud rate does not matter over USB). ModemManager, which grabs such ports, was removed from the Pi on 2026-12-05.
- Arming with USB connected is allowed by default in v1.18.0: `CBRK_USB_CHK` defaults to 197848, which switches the "Flying with USB is not safe" check off (`systemCheck.cpp`, `circuit_breaker_params.yaml`). The drone has armed with USB connected before (build tracker, 2026-12-07).
- The cable must be USB-A (Pi end) to USB-C (Pixhawk end); the Pi 4's own USB-C socket is power only. While the Pi holds the Pixhawk's USB, QGroundControl on the PC has no link, so parameters are changed before moving the cable.
- The offboard-loss behaviour PX4 shows does not depend on which port the setpoints arrive on, so the kill test (step 4) can run over USB. For flight the serial lead is the planned link: its JST-GH plug latches while a USB plug is held by friction; it leaves the one USB port free for QGroundControl and firmware updates; and a USB link that drops has to re-enumerate before data flows again. PX4 does not forbid flying on USB (its `CBRK_USB_CHK` description says PX4 recommends against it but that it has worked for development), so this is a choice, not a hard limit.
- **The PC as the middle man** (also not run): the Pixhawk's USB stays on the PC and the MAVLink stream is passed to the Pi over the direct Ethernet cable, as in phase 8 with the simulation. The node then runs with a `udpin://` connection. QGroundControl keeps its link; the hop adds a little delay, which the kill test does not depend on.

### The PC as the middle man: done 2026-12-08, 23:05 to 23:16
- **QGroundControl's own MAVLink forwarding is one way.** Settings, Telemetry, MAVLink Forwarding, host `192.168.50.2:14540` (saved as `forwardMavlink` and `forwardMavlinkHostName` in `%APPDATA%\QGroundControl\QGroundControl.ini`; it applies after a restart). After the restart the Pi received about 360 messages a second, but a parameter request sent from the Pi got no answer in 5 s. Switched off again.
- **`tools/mav_relay.py`, standard library only:** opens COM3 itself and passes MAVLink both ways: everything from the Pixhawk, cut into whole frames, to the Pi (`192.168.50.2:14540`) and to QGroundControl (`127.0.0.1:14550`); everything either sends back, to the Pixhawk. For that, QGroundControl's "Automatically connect to a Pixhawk board" (Settings, Comm Links, AutoConnect) is off and its UDP auto-connect stays on; QGroundControl then finds the vehicle on UDP 14550 as with the simulation.
```powershell
python -I tools/mav_relay.py        # Windows; prints counts every 10 s
```
- **Checked from the Pi** (pymavlink from the MAVProxy virtual environment, `~/venvs/mavproxy`): 1,082 messages in 3 s from the Pixhawk, and a request for `MAV_1_CONFIG` answered at once (102).
- **The node on the Pi against the real Pixhawk:** `./build/node/shirt_node node/config/bench.conf connection=udpin://0.0.0.0:14540` gave "connected to PX4 ... mode Hold" in 1.05 s and "waiting for the pilot to switch to Offboard"; PX4's GPS pre-arm warnings (speed accuracy, vertical position error, indoors) came through. It never armed. When `timeout` stopped it after 60 s it asked PX4 for Hold (PX4 was already in Hold, disarmed). QGroundControl, connected through the relay at the same time, then showed "Connection to mission computer lost": PX4 had counted the node as its onboard computer and noticed its heartbeat stop.
- **To go back to QGroundControl on USB:** stop the relay (Ctrl-C, or end its python process) and switch "Automatically connect to a Pixhawk board" on again. A copy of the settings file from before is `%TEMP%\QGroundControl.ini.before-relay`.

### Step 4: the kill test, props off (passed 2026-12-08, 23:43)
Real Pixhawk on PX4 1.18.0, battery connected, all four props off (owner), radio in the owner's hand with the kill switch ready; the node on the Pi reaching PX4 through `tools/mav_relay.py` on the PC; a second copy of the stream logged on the Pi by `tools/mav_watch.py` (`--also 192.168.50.2:14541` on the relay).
- **Node:** `./build/node/shirt_node node/config/bench.conf connection=udpin://0.0.0.0:14540 bench_allow_ground=true hold_altitude=false sweep_amplitude=0.15 run_s=0`. `bench_allow_ground` is a new, default-off flag in `node/src/main.cpp`: the node normally streams the zero setpoints that let Offboard be selected only when PX4 says the drone is in the air, so on the bench Offboard could not be selected without it. The Pi's copy of the node (built 2026-12-06) got the same two-line change and was rebuilt there (15 s).
- **Settings changed for the test only, all put back at 23:45 and read back:** `EKF2_REQ_EPH` 3.0 to 5.0 m, `EKF2_REQ_EPV` 5.0 to 8.0 m, `EKF2_REQ_SACC` 0.5 to 1.0 m/s, `EKF2_REQ_HDRIFT` 0.1 to 0.5 m/s, `EKF2_REQ_VDRIFT` 0.2 to 0.8 m/s (indoors PX4 would not accept GPS, and Offboard needs a horizontal velocity estimate), and `COM_DISARM_PRFLT` 10 to 60 s (PX4 disarms 10 s after arming if the drone does not take off). With the five limits raised PX4 accepted GPS within seconds. The owner's approval covered each change.
- **What happened (times from the Pi's log):** first attempt: armed 23:39:59 in Stabilized, disarmed by PX4 at 23:40:09 (the 10 s rule). Second: armed, PX4 reported "Takeoff detected" at 23:43:00 and "Landing detected" at 23:43:05 (throttle above idle in Stabilized), Offboard was requested from the Pi with `MAV_CMD_DO_SET_MODE` at 23:43:07 and accepted, and PX4 disarmed by landing at the same moment. Third: armed in Offboard at 23:43:47 with the node streaming yaw commands ("Offboard active", "tracking engaged").
- **Kill:** `pkill -9 -x shirt_node` at 23:43:55.768. PX4: "Failsafe activated" at 23:43:56.831 (**1.06 s**, against `COM_OF_LOSS_T` 1.0 s), mode **Hold** at 23:43:57.229, as `COM_OBL_RC_ACT` 5 sets. "Connection to mission computer lost" followed at 23:44:01.991 (6.2 s; `COM_OBC_LOSS_T` 5 s). PX4 disarmed itself at 23:44:47 (the raised 60 s rule), and its mode then read Offboard again, disarmed.
- PX4 logs on the SD card: `log/2026-12-09/04_41_23.ulg` and `04_45_11.ulg` (UTC names). Not downloaded.
- **Not covered:** the serial link to TELEM2 (no lead yet; the relay stood in for it); the radio-loss failsafe; one kill only, not repeated; `NAV_DLL_ACT` on the real drone is still 0.

### The battery read 0% after the flash (found and fixed 2026-12-08, 23:32)
With a freshly charged pack connected, QGroundControl showed 0%. PX4 read the voltage correctly (12.38 V, about 4.13 V a cell) but reported 2,564 mAh already used against the 1,800 mAh capacity set, so 0% left. The count did not grow over 13 s, so it was left over from earlier in that boot; where it came from was not found. A reboot of the disarmed Pixhawk with the battery connected reset it: 0 mAh used, 100%. The calibration was not the cause: `BAT1_V_DIV` 18.5124 and `BAT1_A_PER_V` 36.3675 are the same as before the flash.

### Still open
- After the flash, before any flight: the props-off checks again (motor order and direction, radio, kill switch). Not done.
- Step 2: the link itself, once the three wires are in. The node on the Pi is the 2026-12-06 build, older than the source on the PC.
- The geofence action (Hold now, Return in the simulation).

## Phase 10 steps 1-2 and phase 10A steps 5-6: site file, site world, routes, figures (2026-12-08 and 09)

Written by the agent that did the work, brought in unchanged apart from the headings. No coordinates here: sizes and distances only. Everything made from the KML stays in
`sources/downloads/boundaries/` (git-ignored) or `sim/gazebo/worlds/site_*` / `sim/gazebo/models/` (git-ignored).

### 1. KML reader `tools/kml_site.py` (phase 10 step 1): done

Command (Windows, Git Bash, from the repo): `python -I tools/kml_site.py --check` (0.6 s).

Writes in `sources/downloads/boundaries/` (checked with `git check-ignore`: covered by `sources/downloads/`):
`site.json`, `route_house.json`, `geofence_house.plan`, `geofence_site.plan`.

How it works
- Latitude/longitude to local metres on the WGS84 tangent plane at the launch point (meridian and prime-vertical
  radii there). Frame x east, y north, origin at the launch point (the Gazebo world frame).
- `--check` recomputes the perimeters and the gap straight from latitude/longitude with Vincenty's formula.
- Launch point: the KML has none. Default = the spot in the building area farthest from both its edge and the
  placeholder house block (0.25 m grid search). `--launch E,N` (metres from the building area's centroid) overrides.
- House block: NOT MEASURED. Placeholder 12 x 9 m footprint, 7 m roof, at the building area's centroid, turned to its
  longest side (`HOUSE_PLACEHOLDER` in the script; `house_block.placeholder = true` in site.json).
- Patrol route: house edge moved in 3 m (`--setin`, a choice), mitred corners, anticlockwise from the corner
  nearest the launch point, 5 m up (`--route-alt`, a choice).
- Geofences (QGroundControl plan format, PX4 firmware type, quad): `geofence_house.plan` = the building area as one
  inclusion polygon; `geofence_site.plan` = house area + forest area + a 10 m wide corridor joining their nearest
  points, reaching 5 m into each (PX4 treats inside any inclusion polygon as inside). No mission items; planned home
  = launch point. Fence height is not in the plan (GF_MAX_VER_DIST).
- Cleaning: closing point dropped; corners < 0.05 m apart merged; corners < 0.01 m off the line through their
  neighbours dropped (none: a first run with a 0.05 m threshold dropped a real corner; fixed).

The shapes, sizes and distances of the areas are left out of this copy.

- Not done: loading the geofence in QGroundControl over the satellite map (the owner's check; needs QGC's window).

### 2. World from the site file (phase 10 step 2)

Code: `sim/gazebo/make_world.py --site [site.json] [--name home] [--fill SPACING --fill-area forest_area --seed 1
--trunk-height 12 --trunk-radius 0.10,0.25]`. Additive changes only: `_model_folder()` and `_things_xml()` got an
optional `prefix` argument (default "scene", so the layout mode is unchanged: both scene worlds rebuilt into a scratch
folder came out byte-identical to the ones in `sim/gazebo/worlds/`), a new site section, and `--site` dispatch in
`__main__`. `.gitignore` gained `sim/gazebo/worlds/site_*` (meshes go to `sim/gazebo/models/site_<name>/`, already
ignored). Checked with `git check-ignore`.

- World origin = launch point, x east, y north. The world's `spherical_coordinates` are set to the launch point
  (git-ignored file), so PX4's GPS home and the geofence plans agree.
- Both polygons and the patrol route are drawn as thin flat strips on the ground (visual only, no collision; house
  area yellow, forest area blue, route white). House block: one box model named `house_block_placeholder`, with a
  comment "PLACEHOLDER, NOT MEASURED" in the world file and `house_block.placeholder` in site.json.
- Trunks: from `site.json` "trees" (empty until the survey) and/or `--fill`: dart throwing inside the polygon until
  4,000 darts in a row find no room; each trunk a cylinder (radius random 0.10-0.25 m, 12 m tall), collision and
  visual drawn as one mesh (reuses `_things_xml`/`_write_shapes_mesh`).
- Check: read back from the outline meshes written into the world, the perimeters, the gap and the extents match the KML to the centimetre.

- `python -I sim/gazebo/make_world.py --site` -> `site_home` (no trunks). `--name forest4 --fill 4` -> `site_forest4`:
  random trunks, least spacing 4.01 m, all inside the forest area.

#### Site world flight: attempted 23:38-23:42, failed before flying; not yet flown
- `BUILD=~/build/shirt_node_routes bash tools/site_patrol.sh site_home geofence_site.plan` (WSL; new script: starts
  run_sim.sh --world site_home --headless --no-qgc, GPU drawing; uploads the fence with `tools/fence_upload.py`
  (pymavlink, reads it back and compares vertices); flies `route_house.json` with the node's route mode; lands; checks
  the true track against the building area and the placeholder block).
- PX4 and Gazebo started in site_home (Mesa 26.2.8 on the card), home set. Two faults, both mine:
  1. The script waited for "Ready for takeoff", which PX4 never prints with `--no-qgc` (its preflight check wants a
     ground station: "Preflight Fail: No connection to the GCS"). Fixed in site_patrol.sh and route_flights.sh: wait
     for "Startup script returned successfully" and "home set" instead (the node connects as the ground station).
  2. I edited the script while bash was still reading it; bash then hit a syntax error at the edit point and exited
     without stopping Gazebo. PX4 had gone; the Gazebo server (site_home) was stopped by hand with stop_sim.sh at
     23:42:41. Nothing was flown, the fence was not uploaded.
- Then PX4 was handed over to the "Project audit and evaluation" session (about 90 minutes of test sets).

### 3. Routes and route follower (phase 10A step 5): code done and unit-tested; flights not yet flown

- `tools/plan_route.py`: free-space map at one flight height, 0.25 m grid, every collision shape grown 1.5 m in radius
  and height (`make_world.layout_shapes(margin=1.5)` with the scene's SCENE_BUILD choices; `inside_shape()`), ground
  clearance 1.0 m; clearance map (8-neighbour Dijkstra); A* with a cost for room under 2.5 m beyond the margin;
  straightening that keeps at least min(1.0 m, the room the path had). Goals: random (seeded) reachable cells 1.0 m+
  clear whose straight line from the launch point is blocked; every route is out and back (ends at the launch point,
  so a series never needs PX4's straight flight home through trees). Writes `sim/environments/<scene>/routes/`
  (`route_<k>.json`, `plan.json`, `free_<h>.png`; git-ignored under `sim/environments/`).
- Survey (`--survey`), share of the map free with the 1.5 m margin:
  - Grass and trees: 69.9% at 1.5 m, 64.6% from 3 m up; 81% of the search box at every height.
  - Pine Ridge: 46-49% of the map at 1.5-8 m, but only 11.1% of the search box at 1.5 m, 2-8% higher. The forest's
    inside has no free cell at any fixed height: crowns start 2-3 m above the ground for most trees, and with 1.5 m
    kept above and below, a drone needs crown bottoms 3 m above the ground plus the 2.6 m relief. Pine Ridge routes
    therefore run along the forest edge and between its outer trees, not through it.
- Routes planned (seed 1): Grass and trees, height 3.0 m, goals 20-42 m out: 10 routes, 45-98 m out and back,
  3-5 corners, nearest shape to the planned line 2.47 m (route 5: 1.97 m). Pine Ridge, height 1.5 m, goals 10-40 m
  out: 10 routes, 27-101 m, 3-7 corners, nearest shape 2.45-2.63 m.
- Node route mode (`source = route`, `route_file`, optional `route_height_m`, `route_speed_m_s` (default 1.0),
  `route_lead_max_m` (1.5), `route_arrive_m` (0.5)): new `node/src/control/route.{hpp,cpp}`; `Px4Link::send_position`
  (MAVSDK set_position_velocity_ned); main.cpp additions only (route branch, nothing else changes for other sources).
  A carrot moves along the route at the route speed capped at `max_forward_m_s`; waits while 1.5 m or more ahead of the
  drone; the setpoint handed to PX4 is never more than 1.5 m from the drone; at each corner it stops until the heading
  (slewed at `max_yaw_rate_deg_s`) is within 15 deg of the next leg; done when at the end with the drone within 0.5 m,
  then asks PX4 for Hold. Same safety state machine: the pilot leaving Offboard or link loss ends it (standby: hands
  back and resumes from the nearest point at most 10 m ahead of the progress made). Before Offboard the zero setpoints
  hold the route height; start_at_home faces along the first leg.
- Unit tests: separate `node/tests/test_route.cpp` -> `route_tests` (CMake: route.cpp added to node_core, new test
  target). Build `~/build/shirt_node_routes` (WSL, Ninja, MAVSDK + NCNN prefixes): no warnings; `node_tests` 61 tests,
  638 checks, 0 failed; `route_tests` 9 tests, 787 checks, 0 failures (23:37, after another session's main.cpp edit).
- `tools/score_route.py`: `record` (Gazebo truth pose of x500_mono_cam_0, 20 per simulated second), `score`
  (nearest approach to any shape surface over the airborne track, contacts < 0.38 m, time start->goal->end, track
  error, height error, speed, ground clearance; pass = no contact, nearest > margin, completed), `summary`. Checked on
  a synthetic track (route 0 offset 0.2 m): nearest 2.42 m, pass.
- `tools/route_flights.sh <scene> [first] [last]`: one simulation, all routes in a row, logs/scores/summary to
  `~/node_logs/routes_<scene>_<time>/`. Not run yet.
- `tools/fence_upload.py`: geofence upload and read-back. Not run yet.

### 4. Phase 10A step 6: figures in the copies (code done 23:45-00:10, not flown)

PX4 was handed to the audit session at 23:42; this is code only.
- `make_world.py --layout <scene> --figure-paths standable` -> `sim/gazebo/worlds/scene_<scene>_figures.sdf` (own
  world, so the plain copies stay as they are; ignored by `scene_*`). `standable_figures()` turns the shirt_turns
  paths (target arc with two turnarounds: 3 s facing the drone, 8 s back turned; crosser across in front) about the
  launch point, tries every 5 deg and arc radius 9/8/10/7/11 m (then a narrower +-25 deg arc with a +-5 m crosser),
  keeps those whose every waypoint is on the layout's standable map and 0.5 m clear of every shape (at 0.2, 0.9 and
  1.7 m above the ground), and picks the one where trees hide the target's torso from a camera hovering 2.5 m over the
  launch point for the shortest longest stretch. Waypoints lifted to the ground (`_lift_waypoints`).
  - Grass and trees: radius 9 m, +-35 deg, crosser +-7 m, facing Gazebo 0 deg (PX4 heading 90, as shirt_turns);
    39 of 72 directions fit; target never hidden by trees (so this copy has no hiding test, unlike shirt_turns' box);
    target lap 61.5 s, crosser 23.5 s. 58 s to build.
  - Pine Ridge: nothing fits at +-35 deg (its launch point is at the edge of the terrain); with +-25 deg / +-5 m one
    direction of 648 fits: radius 10 m, facing Gazebo 135 deg (PX4 heading 315); target hidden by trunks and crowns
    17.6% of its 57 s lap, longest 2.8 s (just under the node's 3 s stop: a hard test). 18 s to build.
- `tools/truth_bridge.py` (small additive changes): figure heights now taken from the waypoint height minus 1 m
  (the ground under the figure; 0 in the flat shirt_* worlds, so they are unchanged), and upright cylinder collisions
  (trunks and crowns) hide figures in the truth as boxes do. `tools/actor_truth.py`: `load_cylinders`,
  `segment_hits_cylinder`, `sight_blocked`, and a lenient world parser (comments stripped first: the copies' header
  comment holds "--layout", which strict XML parsers reject; the bridge would have failed on any scene world). Checked:
  shirt_turns 0 cylinders / 2 actors / 2 boxes, shirt_follow 0/2/1, Grass and trees copy 187 cylinders, Pine Ridge
  1,267; segment-cylinder cases (through, above, beside, slanted through, short of) all correct.
- `tools/scene_phase6.sh <scene> [runs] [seconds]`: builds the figures world if missing, starts it (GPU drawing,
  --no-qgc), the truth bridge, `node/tests/vision_test.sh` with identity=colour, world=..., start_at_home=true,
  start_yaw_deg from the world record; lands; stops. Not run yet.

### Flights, 2026-12-09 (PX4 handed over at 01:20 after the audit session)

Build first (01:25): `~/build/shirt_node_routes` rebuilt with the current sources (other sessions had changed them):
node_tests 64 tests, 649 checks, 0 failed; route_tests 9 tests, 787 checks, 0 failures; no warnings.

Fault found and fixed at 01:25: rewriting files with Python's `write_text` on Windows had given five of my files CRLF
line ends (`tools/site_patrol.sh`, `tools/route_flights.sh`, `tools/kml_site.py`, `tools/actor_truth.py`,
`sim/gazebo/make_world.py`); bash in WSL refused the two scripts ("pipefail: invalid option name"). All five put back
to LF (`git diff` then shows only the real changes).

#### Site world (phase 10 steps 1-2): passed, 01:26-01:29 and 01:30
`BUILD=~/build/shirt_node_routes bash tools/site_patrol.sh site_home geofence_site.plan` (WSL)
- PX4 up with a home position 21 s after the start command; server drawing on the AMD card (Mesa 26.2.8).
  Real-time factor 1.006 over 9.8 s, camera 30.0 frames per simulated second, 29.9 per real second.
- The node (route mode, component=groundstation) armed, took off to 5 m, joined the patrol route, flew the lap and
  asked for Hold. `px4-commander land`: landed and disarmed.
- True track (Gazebo pose): every airborne sample inside the area (route set in 3 m: up to 0.73 m outside the route
  line, at corners); track error at patrol height median 0.06 m, 95th percentile 0.61 m.
- Geofence: the fence upload in that run failed (`python3 -I` cannot see pymavlink, which is in the user
  site-packages; fixed: `site_patrol.sh` now calls it without -I). Rerun on its own at 01:30 in site_home
  (`python3 tools/fence_upload.py ...`): geofence_house.plan 1 polygon, 4 vertices, accepted, read back 4, commands
  and vertex counts match, largest vertex difference 0.006 m (the 1e-7 degree integer rounding); geofence_site.plan
  3 polygons, 18 vertices, accepted, read back identical in the same way. PX4 printed nothing about the fence.
  Not tested: a breach (flying across the fence) - that is phase 11 step 2. QGroundControl over the satellite map
  remains the owner's check.
- Logs: `~/node_logs/site_20261209_0126/` (WSL, outside the repo; PX4's .ulg from this world holds the location).

#### Route flights, Grass and trees (phase 10A step 5): 10 of 10 passed, 01:30-01:48
`BUILD=~/build/shirt_node_routes bash tools/route_flights.sh grass_trees 0 9` (WSL; one simulation for all 10)
- PX4 up 19 s after the start command; server on the AMD card (Mesa 26.2.8); real-time factor 1.000 over 9.9 s
  (lowest reported 0.975), camera 30.0 frames per simulated second, 30.1 per real second.
- Routes: height 3.0 m, margin 1.5 m, out and back from the launch point, 45-98 m. Route speed 1.0 m/s (default),
  cap 1.5 m/s, yaw cap 30 deg/s. Truth = Gazebo pose of the drone.
- **10 of 10 passed: 0 contacts; nearest approach to any shape 2.01 m worst (route 5), 2.37 m median, all above the
  1.5 m margin.** Every route ended with "route complete" and Hold at the launch point.
- Track error (horizontal, drone centre to route line): median per run 0.02-0.05 m; 95th percentile 0.13-0.35 m
  (median of runs 0.28 m); largest 0.54 m. Height error max 0.13 m. Speed max 1.12-1.15 m/s (route speed 1.0).
- Time start to end 49-107 s simulated (54-115 s real: the gap is the stop at each corner while the heading turns,
  counted in simulated seconds, plus the real/simulated clock difference); flown 45.0-100.6 m against 45.2-98.4 m
  planned.

| Route | Planned m | Nearest m | Time sim s | Track err 95% / max m | Speed max m/s |
|---|---|---|---|---|---|
| 0 | 81.6 | 2.37 | 90.1 | 0.30 / 0.52 | 1.13 |
| 1 | 53.4 | 2.37 | 62.2 | 0.28 / 0.45 | 1.13 |
| 2 | 60.1 | 2.36 | 69.5 | 0.35 / 0.51 | 1.14 |
| 3 | 45.2 | 2.34 | 49.3 | 0.13 / 0.54 | 1.13 |
| 4 | 98.4 | 2.38 | 107.1 | 0.28 / 0.53 | 1.15 |
| 5 | 82.1 | 2.01 | 90.1 | 0.22 / 0.49 | 1.12 |
| 6 | 62.0 | 2.37 | 67.6 | 0.23 / 0.52 | 1.15 |
| 7 | 64.8 | 2.57 | 71.2 | 0.25 / 0.49 | 1.13 |
| 8 | 87.0 | 2.43 | 95.6 | 0.29 / 0.49 | 1.14 |
| 9 | 72.5 | 2.36 | 81.5 | 0.35 / 0.53 | 1.14 |

- Logs: `~/node_logs/routes_grass_trees_20261209_0130/` (summary.txt, score_<k>.json, track_<k>.csv, node logs).

#### Route flights, Pine Ridge (phase 10A step 5): 10 of 10 passed, 01:48-02:04
`BUILD=~/build/shirt_node_routes bash tools/route_flights.sh pine_ridge 0 9`
- PX4 up 22 s after the start command; **server drawing on the AMD card: real-time factor 0.997 over 9.8 s (lowest
  reported 0.314), camera 30.0 frames per simulated second, 29.9 per real second.** (With software drawing on
  2026-12-08 this copy ran at 0.505 and 15.2 frames per real second; on the card it holds real time.)
- Routes: height 1.5 m above the launch point, margin 1.5 m, out and back, 27-101 m. They run along the forest's
  edge and between its outer trees: with the margin kept above and below, the forest's inside has no free cell at a
  fixed height (crowns 2-3 m up). So this is not yet "flight through the forest".
- **10 of 10 passed: 0 contacts; nearest approach 2.32 m worst (route 6), 2.48 m median, all above 1.5 m.**
- Track error median per run 0.02-0.07 m; 95th percentile 0.13-0.46 m (median of runs 0.29 m); largest 0.56 m.
  Height error max 0.12 m. Speed max 1.13-1.19 m/s. Time 35-109 s simulated (37-117 s real); flown 28.2-102.8 m
  against 26.7-100.7 m planned.

| Route | Planned m | Nearest m | Time sim s | Track err 95% / max m | Speed max m/s |
|---|---|---|---|---|---|
| 0 | 100.7 | 2.51 | 109.4 | 0.26 / 0.50 | 1.15 |
| 1 | 56.7 | 2.52 | 65.5 | 0.28 / 0.42 | 1.18 |
| 2 | 50.1 | 2.47 | 58.4 | 0.31 / 0.50 | 1.19 |
| 3 | 65.6 | 2.46 | 74.0 | 0.28 / 0.49 | 1.14 |
| 4 | 34.4 | 2.56 | 41.6 | 0.37 / 0.46 | 1.13 |
| 5 | 60.7 | 2.44 | 71.6 | 0.37 / 0.48 | 1.14 |
| 6 | 40.3 | 2.32 | 44.0 | 0.13 / 0.49 | 1.14 |
| 7 | 26.7 | 2.44 | 34.5 | 0.46 / 0.56 | 1.13 |
| 8 | 78.8 | 2.48 | 87.0 | 0.29 / 0.50 | 1.15 |
| 9 | 88.8 | 2.51 | 102.5 | 0.26 / 0.54 | 1.14 |

- Both copies together: 20 of 20, largest track error 0.56 m against the 1.5 m margin. Phase 10A step 5's done-when
  also asks for the same with the Pi in the loop: not done.
- Logs: `~/node_logs/routes_pine_ridge_20261209_0148/`.

#### Phase 6 test, Grass and trees copy (phase 10A step 6): 10 of 10 passed, 02:04-02:33
`BUILD=~/build/shirt_node_routes bash tools/scene_phase6.sh grass_trees 10 125` (world scene_grass_trees_figures,
truth bridge with tree occlusion, `vision_test.sh` identity=colour, start_at_home=true, start_yaw_deg=90).
- Server on the AMD card: real-time factor 1.010 before the runs (lowest reported 0.993) and 1.008 after (0.997);
  camera 30.0 frames per simulated and per real second.
- **Passed 10 of 10:** worst offset 0.23-0.25, mean 0.09, lock at 0.0 s after Offboard in every run, switches 0;
  crossings kept 104 of 108; back views held 39 of 40; gaps re-seen within 3 s 199 of 199 (longest 0.5-1.2 s);
  locked box to true box 6 px; latency 24-30 ms median, 29-44 ms 95th percentile; detector 7.8-8.2 ms.
- "wrong" frames (locked on another figure, under 1 s each, so not switches): 0 in 5 runs, 2-20 in the other 5.
- Trees never hide the target on this copy's paths, so the gaps above are detector misses and crossings, not hides.
- Logs: `~/node_logs/phase6_grass_trees_20261209_0204/`.

#### Not run (usage limit reached; stopped at 02:33 on the coordinator's word)
- Phase 6 test in the Pine Ridge copy (`bash tools/scene_phase6.sh pine_ridge 10 125`; world
  scene_pine_ridge_figures is built: radius 10 m, +-25 deg arc, +-5 m crosser, PX4 heading 315, target hidden by
  trees 17.6% of its lap, longest 2.8 s). Step 6's done-when (phase 6 marks in two copies) is therefore met in one.
- Route flights with the Pi in the loop (the second half of step 5's done-when).
- Simulation stopped: `stop_sim.sh` at 02:32:59; `pgrep -x px4` empty; no world clock on px4sim. The three
  long-standing Gazebo processes (PIDs 302, 434, 435, up since WSL started) are not mine and were left alone.

### Phase 6 test, Pine Ridge copy (phase 10A step 6): 0 of 10 passed, 2026-12-09 09:26-09:36

Checked first: `pgrep -x px4` empty, no world clock on px4sim. Node rebuilt in `~/build/shirt_node_routes` with the
current sources (node_tests 64 tests, 649 checks, 0 failed; route_tests 9 tests, 787 checks, 0 failures).
`BUILD=~/build/shirt_node_routes bash tools/scene_phase6.sh pine_ridge 10 125` (world scene_pine_ridge_figures:
arc radius 10 m, +-25 deg, crosser +-5 m, PX4 start heading 315; server on the AMD card).
- Real-time factor 0.994 before the runs (lowest reported 0.282, at start-up) and 0.998 after (0.770); camera 30.0
  frames per simulated second, 29.8-30.0 per real second. So the speed is not the cause.
- **Passed 0 of 10. Every run ended with "target lost for 3 s" (node asked for Hold, as designed):** eight after
  23-24 s of tracking, one after 7 s, one after 4 s. While it tracked: worst offset 0.15-0.25, no switch to the
  crosser, no wrong-figure frames, crossings kept 25 of 26, back views held 8 of 9, lock 0.0 s after Offboard (1.8 s
  once), box error 2-6 px, latency 24-32 ms median, detector 8.3-9.7 ms.
- What happened (run 1, vision log): from about 3 s before the stop the detector found no person at all (n_det 0)
  while the target stood about 9.2-9.8 m away near the image centre with a true box about 31 x 100 px. The truth
  bridge called the target visible for parts of that time (its rule: the line to the torso centre is clear of the
  trunk and crown cylinders) and hidden for the rest; the lock held its evidence (+8) until the 3 s stop. So trunks
  and crown slices cover enough of the figure for the stock YOLO11n to miss it, and for longer than the torso-line
  rule predicted (2.8 s longest when the paths were fitted). Not examined further (no frames were recorded).
- The same detector, node and settings passed 10 of 10 in the Grass and trees copy, where trees never hide the target.
- Reading: the failure is the 3 s stop against a figure behind trees, which is what checkpoint 4/5 work is about; it
  is not a fault of the lock, the tracker or the yaw loop. Ways forward (not tried): fit the Pine Ridge paths with a
  stricter hiding rule (whole body box, not torso line, and a shorter longest hide), or record video
  (`record_video=`) to see what the detector gets; the phase 6 pass marks in a second copy are not met yet.
- Logs: `~/node_logs/phase6_pine_ridge_20261209_0926/` (summary.txt, run CSVs, vision logs, bridge.log).
- The script stopped the simulation (`stop_sim.sh`); afterwards `pgrep -x px4` empty and no px4sim world clock.

### Pine Ridge refit with a whole-body hiding rule, and a rerun with video: 0 of 10 again; the detector is the cause (2026-12-09 09:37-09:50)

Code (small, additive):
- `tools/actor_truth.py`: `body_cover(cam, x, y, ground, cylinders, boxes)` - share of a 0.55 x 1.8 m upright body
  rectangle (turned to face the camera, 4 x 6 points) whose line to the camera passes through a trunk/crown cylinder
  or a box; `BODY_COVER_HIDDEN = 0.5`.
- `tools/truth_bridge.py`: new `hidden_from()`. Worlds with cylinders (the scene copies): hidden = body_cover > 0.5,
  for both the phase 5 line and every figure's `visible` flag. Worlds without cylinders (shirt_*): the old torso-line
  test against boxes, unchanged.
- `make_world.py standable_figures()`: hidden by the same body_cover rule (the shapes converted to cylinders exactly
  as the bridge reads them from the world), checked every 0.2 s of the lap; more sizes (arc +-35/25/20/15 deg, radius
  6-11 m); the crosser line is now chosen separately (at 4.5/3.5/5.5/6.5 m, half-length up to the size's), the first
  standable and clear one; aims for a longest hide of 1.5 s or less (`max_hide`). (On the way: a heredoc turned a
  "\n" in the patch into a real line break; fixed, file compiles, LF line ends kept.)
- `tools/scene_phase6.sh`: `VIDEO_RUN1=1` records run 1 (`record_video=`), then the other runs, one score table.

Refit (`python -I sim/gazebo/make_world.py --layout pine_ridge --figure-paths standable`, 3.6 s):
- With the crosser tied to the arc as before, only 2-3 of 1,440 direction-size pairs fit (the standable map near
  Pine Ridge's launch point, at the terrain's edge, is the limit; loosening the shape clearance to 0.3 or 0.1 m or
  hovering at 4 m did not help): best longest hide 2.4 s by the body rule (2.8 s at 4 m hover).
- With the crosser placed separately: 17 of 1,440 fit; chosen: radius 8 m, the full +-35 deg arc, crosser +-4 m at
  3.5 m, facing Gazebo 75 deg (PX4 heading 15); target more than half hidden 6.1% of its 59 s lap, **longest 1.8 s**
  (the shirt_turns box hid the target about 1.8 s too). 1.5 s was not reached: with 2 deg steps the best is 1.6 s,
  on a narrower +-20 deg arc with a +-3 m crosser; the full-size 1.8 s paths were kept.

Rerun (`VIDEO_RUN1=1 BUILD=~/build/shirt_node_routes bash tools/scene_phase6.sh pine_ridge 10 125`; PX4 free and
no px4sim clock checked first; AMD card; real-time factor 0.961-1.0, camera 28.8-30 frames per real second):
- **0 of 10.** 4 runs never reached Offboard (no lock with the target within 0.4 of the image centre in 30 s,
  including the video run), 6 stopped on a 3 s loss 0-4 s after Offboard. No switch; crossings kept 3 of 5.
  Worse than the first fit (which tracked 23-24 s each time).
- **Detector check** (`score_vision.py --detection` over each set's vision logs; frames where the figure is visible):

| Copy, run set | target 60-100 px | target 100-160 px | target 160+ px | crosser 160+ px |
|---|---|---|---|---|
| Pine Ridge refit (09:40) | - | **21.6%** of 4,833 | 78.6% of 2,533 | 87.5% of 7,257 |
| Pine Ridge first fit (09:26) | 79.0% of 2,859 | **39.7%** of 7,555 | - | 84.0% of 10,359 |
| Grass and trees (02:04, passed 10/10) | - | **98.5%** of 42,075 | 98.9% of 1,794 | 93.3% of 21,964 |

  (IoU 0.5 with the true box; IoU 0.3 gives the same within 1%.)
- The recorded video (run 1; boxes drawn with `tools/overlay_run.py --truth`; frames looked at 29-62 s) shows the
  target standing clear of every trunk, about 150 px tall at 6-8 m, against the dark brown trunks and shaded green
  crown shapes, with no detector box on it; the green-shirted crosser beside it is found. So in this copy the stock
  YOLO11n misses the dark blue figure against the dark plain-shaped forest most of the time, covered or not. The
  hiding rule is not the cause; it only shortens the predicted hides.
- Not done (for whoever picks this up): make the copy's look less dark (lighter trunk/crown colours, the crown
  shapes not casting shadows) and rerun; or run the phase 6 Pine Ridge test with `detector=truth` to test the lock
  and the yaw loop apart from the detector. Gazebo frames are not used to judge perception (SIM_PLAN), so the
  detector itself is not tuned to them.
- Files left (not in git): video and overlay in
  `scratch\p10_v\` (run1.avi, run1_overlay.mp4, f0-f3.jpg);
  logs `~/node_logs/phase6_pine_ridge_20261209_0940/` (run 1 with run1.avi in `run1/`).
- The script stopped the simulation; afterwards `pgrep -x px4` empty and no px4sim world clock.
- Note: the Grass and trees figures world was fitted with the old torso rule; with the bridge's new body rule its
  truth may now call a figure hidden where it is more than half covered. Its 10 of 10 (02:04) was scored with the old
  rule; not rerun.

### Three follow-ups (2026-12-09 from 09:50): truth detector, light copy, Grass and trees refit

Code: `make_world.py --look light` (with `--layout`; world name gets `_light`, so the copies as built are unchanged:
both plain scene worlds rebuilt into a scratch folder came out byte-identical). Visual changes only: trunk colour
0.62 0.50 0.38 (was 0.33 0.23 0.15), crown colour 0.42 0.66 0.40 (was 0.12 0.33 0.14), crown visual
`<cast_shadows>false</cast_shadows>`; same meshes, same collisions; recorded in the world's .json ("look").
`tools/scene_phase6.sh`: `LOOK=light` picks/builds `scene_<scene>_figures_light`.
Grass and trees figures refitted under the whole-body rule (09:49): the same paths come out (radius 9 m, +-35 deg,
crosser +-7 m at 4.5 m, facing Gazebo 0 deg / PX4 heading 90), 48 of 72 directions fit, target never more than half
hidden. Pine Ridge light figures world: same paths as the refit (radius 8 m, facing 75 deg, longest hide 1.8 s).

### 1. Pine Ridge, detector=truth, first attempt 09:50-09:58: Gazebo crashed during run 1
`bash tools/scene_phase6.sh pine_ridge 10 125 detector=truth`
- Run 1 tracked 119 s with true boxes: worst offset 0.25, mean 0.08, crossings kept 14 of 14, back views held 3 of 3,
  gaps re-seen within 3 s 17 of 17 (longest 2.2 s), no switch - then the Gazebo server crashed: segmentation fault in
  the card driver (`libgallium-26.2.8.so`, Mesa 26.2.8 in ~/opt, d3d12), "Address not mapped" (sim.log). PX4 lost its
  simulator; the node stopped on "link to PX4 lost" and PX4 stayed in Offboard with nothing to fly. Runs 2-10 could
  not connect ("no autopilot ... within 20 s") and count as never in Offboard; the script then stopped everything.
  Real-time factor before the crash 0.999. Logs `~/node_logs/phase6_pine_ridge_20261209_0950/`.
- Retried once (below).

### 1 (retry). Pine Ridge, detector=truth, 09:58-about 10:09: cut short when WSL stopped answering
`bash tools/scene_phase6.sh pine_ridge 10 125 detector=truth` (PX4 free and no px4sim clock checked first).
- Real-time factor 0.892 at the start (lowest reported 0.217), camera 26.8 frames per real second.
- Runs 1, 2 and 3 each tracked the full 125 s ("run time reached: asking PX4 for Hold"); their score lines were not
  read before WSL failed. Run 1 of the first attempt (09:50, also true boxes) tracked 119 s with worst offset 0.25 and
  every crossing, back view and gap kept before Gazebo crashed. So with true boxes the lock and the yaw loop hold among
  the Pine Ridge trees; that is what can be said so far.
- At about 10:09 the background job ended with exit 15 (terminated) and every WSL command since returns "Catastrophic
  failure, Wsl/Service/E_UNEXPECTED" (Windows still lists Ubuntu-24.04 as Running). I did not restart or shut down WSL
  (other sessions, and the owner's quiet-PC benchmark). Whether my PX4/Gazebo processes are still alive cannot be
  checked from here; if WSL comes back with them, `bash sim/gazebo/stop_sim.sh` stops them (they are mine:
  world scene_pine_ridge_figures).
- Logs (when WSL is back): `~/node_logs/phase6_pine_ridge_20261209_0958/` and `~/node_logs/p10_p6_pr_truth2.txt`;
  `python3 -I tools/score_vision.py --min-s 120 $(cat ~/node_logs/phase6_pine_ridge_20261209_0958/vision_runs.txt)`
  scores the runs that finished (vision_test writes the list as it goes).

### Not run (the coordinator's hold for the owner's benchmark, about 10:05)
- 2. Light Pine Ridge copy with the YOLO detector (`VIDEO_RUN1=1 LOOK=light bash tools/scene_phase6.sh pine_ridge 10
  125`; the world `scene_pine_ridge_figures_light` is built).
- 3. Grass and trees figures (refitted under the whole-body rule) with the detector (`bash tools/scene_phase6.sh
  grass_trees 10 125`; world rebuilt).

### After WSL restarted (10:11): the four truth runs that finished before the failure, scored
`python3 -I tools/score_vision.py --min-s 120 $(cat ~/node_logs/phase6_pine_ridge_20261209_0958/vision_runs.txt)`
- Runs 1-3: pass (123-125 s, worst offset 0.25-0.27, mean 0.08, crossings 16/16 each, back views 4/4 each, gaps
  19-21 re-seen within 3 s, longest 1.8-2.0 s, no switch). Run 4: stopped at 31 s (WSL failing; not counted).
- The full set was then redone from 10:12 (below). Memory before it: 29 GB available.

### 1. Pine Ridge, detector=truth, full set 10:12-10:39: 10 of 10 passed
`bash tools/scene_phase6.sh pine_ridge 10 125 detector=truth` (refit paths; AMD card; identity colour)
- **Passed 10 of 10:** worst offset 0.25-0.27, mean 0.08-0.09, lock 0.0 s after Offboard, no wrong frames, no
  switch; crossings kept 160 of 160; back views held 39 of 39; gaps re-seen within 3 s 185 of 185 (longest 1.8-2.9 s;
  with true boxes a gap is a stretch where the truth calls the target more than half hidden); latency 17-23 ms
  median, 25-59 ms 95th percentile.
- Real-time factor 1.000 before the runs (lowest reported 0.992), 0.789 in the 10 s check after the last run
  (lowest 0.077; another session's model exports were running in WSL; not looked into).
- So among the Pine Ridge trees the lock, the memory through hides and back views, and the yaw loop pass the phase 6
  marks when the boxes are right; the failures with YOLO are the detector's.
- Logs `~/node_logs/phase6_pine_ridge_20261209_1011/`.

### 2. Light Pine Ridge copy with YOLO, 10:39-10:46: 0 of 10 (under heavy load from another session)
`VIDEO_RUN1=1 LOOK=light bash tools/scene_phase6.sh pine_ridge 10 125` (world scene_pine_ridge_figures_light; 29 GB
available before it).
- **The PC was loaded:** WSL load average 24 at the end (another session's `tools/imx500/score_imx_video.py` jobs);
  real-time factor 0.734 before the runs and 0.740 after (camera 22 frames per real second); detector 15.8-18.6 ms a
  frame (8-9 ms earlier today); command latency 55-109 ms median, 160-339 ms 95th percentile. The node's timers run on
  the real clock, so a hide lasts about 1.35 times longer against the 3 s stop. The pass/fail below is not a fair test.
- 0 of 10: 4 never in Offboard (no centred lock in 30 s; run 1, the video run, among them), 6 stopped on a 3 s loss
  after 0-18 s. No switch; crossings kept 8 of 10; back views 1 of 3.
- **Detector hit rate (frames with the target visible, IoU 0.5; the per-frame rate does not depend on the clock):**

| Copy, run set | target 100-160 px | target 160+ px | crosser 160+ px |
|---|---|---|---|
| Pine Ridge plain, refit paths (09:40) | 21.6% of 4,833 | 78.6% of 2,533 | 87.5% of 7,257 |
| **Pine Ridge light, refit paths (10:39)** | **39.3%** of 3,014 | **89.6%** of 2,246 | 87.8% of 4,935 |
| Grass and trees (02:04) | 98.5% of 42,075 | 98.9% of 1,794 | 93.3% of 21,964 |

  (IoU 0.3: 39.6% and 91.2% for the light copy.) Lighter trunks and crowns without crown shadows nearly double the
  hit rate at 100-160 px but stay far below the open lawn's.
- Video of run 1: `~/node_logs/phase6_pine_ridge_20261209_1039/run1/run1.avi` (not looked at yet).
- Looked at one frame of the light video (38 s into run 1): the target stands clear of every trunk, about 140 px
  tall, against pale trunks and grass, and has no detector box (the green crosser nearby is boxed). Copy:
  `scratch\p10_v\light_run1_overlay.mp4`, `light_f0.jpg`.

### 3. Grass and trees, figures refitted under the whole-body rule, YOLO, 10:56-11:24: 10 of 10 passed
Waited for the other session's load to fall first (load average 24 at 10:47, 6.9 at 10:56; one of its jobs was still
running, load about 15 during the set). `bash tools/scene_phase6.sh grass_trees 10 125`.
- Real-time factor 1.000 before (lowest 0.868), 0.985 after (lowest 0.053); camera 30.0 / 29.6 frames per real second.
  Detector 11.5-15.4 ms a frame (8 ms on the quiet PC at 02:04), latency 29-36 ms median, 51-79 ms 95th.
- **Passed 10 of 10:** worst offset 0.24-0.26, mean 0.09, lock 0.0 s, no switch; crossings kept 95 of 106; back views
  held 34 of 40; gaps re-seen within 3 s 185 of 185 (longest 0.5-1.1 s); box error 6 px; "wrong" frames 0-26 a run
  (under 1 s each). 02:04 set (old torso rule, quiet PC): crossings 104/108, backs 39/40.
- Detector hit rate: target 100-160 px 98.7% of 40,869 frames, 160+ px 98.2%; crosser 100% / 93.1%.
- Logs `~/node_logs/phase6_grass_trees_20261209_1056/`.

### Where step 6 stands (2026-12-09 11:24)
- Grass and trees: phase 6 marks met with YOLO (10/10, twice).
- Pine Ridge: met with true boxes (10/10); not met with YOLO (0/10 plain, 0/10 light), because the stock detector
  finds the target at 100-160 px in 22% (plain) / 39% (light) of frames against 98.7% on the lawn copy, even with the
  target in clear view. Gazebo frames are not used to judge or tune perception (SIM_PLAN), so this stays recorded as a
  property of the plain-shape copy rather than a detector fault to fix here.
- Simulation stopped by the script at 11:24; afterwards `pgrep -x px4` empty, no px4sim world clock.

## Phase 10 step 6: the GPS error switch (built 2026-12-08, flown 2026-12-09)

Status: patch written and built in a separate tree; the flight test is waiting for the simulator (see "Test").

### Where things are
- Patch: `G:\DroneProject\sim\gazebo\px4_patches\gps_error_switch.patch` (3 files in `src/modules/simulation/gz_bridge/`: GZBridge.cpp +389, GZBridge.hpp +87, parameters.yaml +90; 5 lines changed in the stock path).
- README: `G:\DroneProject\sim\gazebo\px4_patches\README.md` (modes, presets with sources, file formats, apply/build/run).
- Patched tree: WSL `~/PX4-gpsnoise` (rsync copy of `~/PX4-Autopilot` without `build/`), built as `~/PX4-gpsnoise/build/px4_sitl_default`.
- Test material (now in `sim/gazebo/px4_patches/test/`): `zones.txt`, `trace_synthetic.csv` (synthetic, not a recording), `gps_switch_test.py`, `run_test.sh`, `wait_and_run.sh`, `analyse.py`.
- Shared tree `~/PX4-Autopilot`: only read (source files, `git describe` = v1.18.0). Nothing written there. `run_sim.sh` not changed.

### Why a copy and not a git worktree
A worktree of `~/PX4-Autopilot` shares its `.git/config`; `git submodule update --init` there would clone 40 submodules again from GitHub (or need submodule URLs changed in the shared config). An rsync copy without `build/` (2.9 GB, local disk, 10 s) carries `.git/modules` along, so no download. Commands:

```
nice -n 19 rsync -a --exclude=/build/ ~/PX4-Autopilot/ ~/PX4-gpsnoise/      # 23:20:44 -> 23:20:54
cd ~/PX4-gpsnoise && nice -n 19 make px4_sitl_default -j12                    # stock build, done 23:22:35 (ccache warm)
## patched sources copied in from a Windows folder (WSL files cannot be edited by the Windows file tools), then
nice -n 19 make px4_sitl_default -j12    # 408 steps (parameter headers regenerated), no errors or warnings
git diff > /mnt/g/DroneProject/sim/gazebo/px4_patches/gps_error_switch.patch
git apply --check -R .../gps_error_switch.patch   # ok
```

Only small download possible during the build: none seen in the build log (Micro-XRCE-DDS client built from the copied submodule).

### Finding in the stock model (read from the source, then measured)
The stock comment says "0.8 m amplitude", but the process is x(k+1) = 0.95 x - 0.02 x + 0.01 * 0.8 * w = 0.93 x + 0.008 w per GPS sample (30 Hz in x500_base). Its steady-state standard deviation is 0.008 / sqrt(1 - 0.93^2) = 0.022 m north, 0.033 m down (x1.5), and its correlation time 14 samples = 0.48 s. East is further scaled by cos(latitude) because the stock code converts metres to longitude without it (0.015 m at the world's 47.398 deg). So stock SITL GPS is about 2 cm of fast jitter, not a 0.8 m wander, while it reports eph 0.9 m and epv 1.78 m. Velocity noise: 0.019 m/s.

### The change
`SIM_GPS_ZONE` (default 0 = stock path, unchanged; read on every GPS sample, so `param set` acts in flight):
1 open, 2 forest edge, 3 under trees (presets), 4 custom (`SIM_GPS_ERR_H/_V/_TAU`, `SIM_GPS_JMP_RT/_SZ`, `SIM_GPS_VEL_SC`, `SIM_GPS_EPH/_EPV`, satellites from `SIM_GPS_USED`), 5 zone map (polygons in Gazebo world metres from the file in `PX4_GPS_ZONE_MAP`, zone picked from the drone's pose in `/world/<w>/pose/info`), 6 trace (CSV `t_s,dn_m,de_m,dd_m,eph_m,epv_m,nsat` from `PX4_GPS_TRACE`, interpolated, looped, satellites below 4 = no fix).
- Error model in modes 1-5: first-order Gauss-Markov per axis with the zone's sigma and correlation time, using the real time step; plus Poisson jumps decaying with the same time constant. Velocity noise = stock process x zone factor.
- `SIM_GPS_USED` < 4 still gives no fix in every mode. A failed mode (missing file) prints an error and stays on stock.
- `gz_bridge status` prints mode, zone now, offset, eph/epv, satellites.
- East offset converted with cos(latitude) in the new modes (true metres).

Presets: open RMSE 1.9 m and under-trees 4.5 m from the Forestry vol. 90 low ends (wiki page); edge 3.2 m midway; all other numbers estimates (README table).

### Test flight, 2026-12-09 02:34 to 02:51 (patched SITL from `~/PX4-gpsnoise`, server on the graphics card)
`bash sim/gazebo/px4_patches/test/run_test.sh` (refuses to start while any PX4 or PX4-started Gazebo runs; uses the unchanged `run_sim.sh` with `PX4_DIR=~/PX4-gpsnoise`), then `python3 sim/gazebo/px4_patches/test/analyse.py <log> sim/gazebo/px4_patches/test/zones.txt` in WSL. The drone hovered at 10 m and went through every mode; the zone-map leg flew east across the two test polygons and back. The log (198 MB) and the run's own logs are kept in `sim/flights/gps_switch_2026-12-09/` (git-ignored). At the end the script set `SIM_GPS_ZONE` back to 0 and stopped only what it had started.

Reported GPS against Gazebo's true position, what PX4 was told, and the estimator's own horizontal error:

| Mode | Time in mode | Horizontal error rms / worst | Height error sd | Reported eph / epv | Satellites | Estimator horizontal error rms / worst |
|---|---|---|---|---|---|---|
| 0 stock | 125 s | 0.025 / 0.059 m | 0.032 m | 0.90 / 1.78 m | 10 | 0.023 / 0.048 m |
| 1 open | 145 s | 1.74 / 2.97 m | 2.57 m | 1.90 / 2.85 m | 16 | 1.65 / 2.64 m |
| 2 forest edge | 115 s | 2.00 / 4.69 m | 5.61 m | 3.20 / 4.80 m | 12 | 1.72 / 3.42 m |
| 4 custom | 79 s | 2.05 / 4.49 m | 2.98 m | 2.51 / 4.01 m | 7 | 1.23 / 2.13 m |
| 6 trace (synthetic file) | 30 s | 4.35 / 5.83 m | 1.33 m | 3.68 / 6.01 m | 9.4 | 2.62 / 4.49 m |
| 5 zone map | 141 s | 5.38 / 10.85 m | 5.73 m | 2.99 / 4.48 m (changing) | 13 (changing) | 5.16 / 8.02 m |
| 3 under trees | 141 s | 5.45 / 10.47 m | 5.52 m | 4.50 / 6.75 m | 9 | 4.93 / 8.42 m |
| 0 stock again | 70 s | 0.028 / 0.061 m | 0.031 m | 0.90 / 1.78 m | 10 | 0.22 / 2.91 m (settling back) |

- **Stock simulated GPS is nearly perfect,** as the source suggested: 2.5 cm rms horizontally while it reports 0.9 m. Every simulated flight before this had GPS far better than it claims.
- **The presets act in flight,** changed with `param set` while hovering. Open ground came out at 1.74 m rms against the 1.9 m aimed for; under trees at 5.45 m against 4.5 m (with jumps, worst 10.5 m).
- **The zone map switched by position:** reported eph went 1.90 m (open), 3.20 m (edge polygon), 4.50 m (trees polygon) and back as the drone flew east and returned, at the polygon edges in `zones.txt`.
- The trace file is synthetic, made to test the format; it is not a recording. No fix loss happened in any mode.
- Not tested: the node's tracking or route tests flown under the forest presets, and PX4's own GPS checks rejecting the under-trees preset at start-up (it started in stock mode).

## Phase 10A step 4: Winter Forest and City copies (2026-12-09)

Built with `scene_layout.py` and `make_world.py` as for the first two copies, checked with `tools/layout_check.py` (all three stages), and flown with `tools/scene_flight.sh --server-gpu --no-qgc` (take-off, hover, land; Gazebo on the AMD card).

| | Winter Forest | City |
|---|---|---|
| Shapes | 3,499 trunks and crowns plus merged snow lumps; 2,333 collision shapes | 2,042 boxes; 1,917 collision shapes |
| Solid in Blender, free in the copy | 17 of 2,000 points (0.85%) | 13 of 2,000 (0.65%) |
| Ground difference | median 0.002 m, worst 0.043 m | median 0.000 m, worst 0.134 m |
| Trunks | 3,499 of 3,499, worst 0.048 m | - |
| Views (5) | 95.2-100% | 96.7-100% |
| Flight | ready 21 s, hover 2.47 m, landed and disarmed | ready 20 s, hover 2.48 m, landed and disarmed |
| Real-time factor, camera | 1.000, 30.0 fps | 0.999, 30.0 fps |

- **Winter Forest:** low snow lumps are merged into 1 m boxes, and only shapes within 10 m of the search box collide (`collide_within`). Two fixes were needed in the exporter: the trunk search (the first pass found 2,360 of 2,382 trunks, worst 0.66 m) and the ground cast (stepping casts gave up in dense clutter at two grid points).
- **City, four rounds:** round 1 (0.5 m scan columns, 0.5 m ground grid) matched except the ground on raised stairs and kerbs (worst 0.333 m); round 3 (0.25 m ground grid) passed the check but flew at 0.624 of real time with 4,594 boxes. Server-only tests put the cost in the box collisions: 0.682 as built, 0.685 without ground-mesh collision, 0.987 without the 1,260 boxes under 1 m, 1.003 with no collisions. Round 4 coarsened the scan to 1 m columns and 1 m height steps and set `collide_within` 10 m.
- `tools/scene_flight.sh` now sets `NAV_DLL_ACT` 0 before waiting for "Ready for takeoff" when QGroundControl is not running, then restores 2, saves and reads it back.
- The copies need only be similar courses for flying the logic through; when precision and speed pull apart, full real-time speed comes first (owner, 2026-12-09).
- Reference pictures of all four copies beside their Blender scenes: `docs/sim-reference/scene-copies.jpg`.

## Phase 10 step 8 and phase 10A step 7: a Gazebo flight played back in Blender (2026-12-09)

One logged flight through the Grass and trees figures copy, played back in the original Blender scene and scored with the node's vision code. Files under the git-ignored `sim/flights/grass_trees_flight1/`.

- **Logging:** `tools/flight_log.py` (15 frames per simulated second: the drone's true pose, each figure's position and heading from the world file's paths, the scene's layout offset). `FLIGHT_LOG=path.json bash tools/scene_phase6.sh ...` runs it. Flown: one 60 s phase 6 run (passed, worst offset 0.24), 1,187 frames over 79.1 simulated seconds, none dropped.
- **Playback:** `env_video.py --flight flight.json --set <folder> [--plan | --frames START COUNT]` (note: `--frames` takes a start frame and a count). The camera follows the logged drone camera with Gazebo's lens and picture size (1.74 rad across, 1280 x 960; the drone's roll is not reproduced); the target becomes the shirt wearer and the crosser a person in a plain top, each walking its logged path with the motion-capture clips. Flight mode renders without Cycles persistent data: with it on, Blender crashed in Cycles' object sync every 11-12 frames (3 crashes); with it off, 54 frames ran without a crash.
- **Camera check (`--plan`):** 1,187 frames, nearest Blender geometry 1.24 m (median 2.0 m), none within 0.3 m, none inside; the target's chest in sight in every frame.
- **Rendered:** flight frames 86-168 (83 frames, about 5.5 s), about 40-45 s a frame on the RTX card.
- **Placement:** in frames 86, 120, 150 and 168 the target's box centre is within 3.2 px across and 2.5 px up and down of the Gazebo figure's at 9 m (Blender's box is 5-12 px taller, taking in arms and hair); the trees stand where the Gazebo shapes stand.
- **Scoring:** `tools/flight_score.py` (`clip-from-render`, `clip-from-gazebo --sim A,B` for the same simulated window, `score-replay`, `report`) and `tools/flight_score.sh` (`vision_replay` in WSL); the shirt classifier through `video_eval.py` (v3.2_a_128, seed 1).

| 5.5 s window | Node replay, Blender | Node replay, Gazebo | Classifier pipeline, Blender | Classifier pipeline, Gazebo |
|---|---|---|---|---|
| First lock on target | 0.47 s | 0.40 s | 0.07 s | never |
| Locked on target, share of frames with it visible | 0.92 | 0.93 | 0.99 | 0 |
| Same, after the first lock | 1.0 | 1.0 | 1.0 | - |
| Wrong locks / target track switches | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

- The node's shares below 1 are the 0.4-0.5 s it needs to build evidence from a cold start. On the Blender frames the classifier called 81 of 82 target crops "target" and all 34 crosser crops "not target"; on Gazebo frames it never locks, since the Gazebo figure is not the shirt.
- Check over the whole flight first (before rendering): node replay on the node's own Gazebo recording, 1,105 frames, locked on target 0.991 of visible frames against 0.975 live, back views 0.993 against 0.981: replay stands in for the node in flight.
- **Not covered yet:** frames 169-985, where the crossings, turns and back views are (about 10 hours of rendering on the RTX card at the current speed). Every mocap-posed person in these frames has the head tipped back about 20 degrees, the same fault as in all v3.x stills (audit finding 66); kept so the frames match the data the models were trained on.

## Phase 10 step 4: QAV250 model (estimated) (2026-12-09)
A QAV250 for PX4 SITL in place of the x500 (2.0 kg, 500 mm). **Every input is an estimate:** the drone has not been
weighed, the frame not measured, the motors not thrust-tested. Refit when the drone is weighed and the first real hover
throttle is logged. Plan and the motor-model formulas: `wiki/references/drone-gazebo-vehicle-models.md`.

### Files
- `sim/gazebo/models/qav250/model.sdf` (and `model.config`): body, four rotors with Gazebo's `MulticopterMotorModel`,
  the x500's sensors (IMU, barometer, magnetometer, GPS, copied unchanged from PX4 v1.18.0's `x500_base`) and PX4's
  `mono_cam` (the same camera as `x500_mono_cam`: 1280 x 960, 99.7°, 30 Hz). Plain shapes, no meshes.
- `sim/gazebo/params/qav250.params`: the PX4 side (rotor geometry, motor range, rate gains, hover throttle).
- `sim/gazebo/params/x500.params`: the x500's own values, now applied at every x500 start, because PX4 keeps parameters
  in its file between runs and a QAV250 run would otherwise leave its values behind (checked: the x500 start after a
  QAV250 run printed `SIM_GZ_EC_MAX1: curr: 1860 -> new: 1000`, and the reverse on the next QAV250 start).
- `run_sim.sh --model qav250`: PX4 is started straight from `build/px4_sitl_default/rootfs` (as its `gz_<model>` make
  targets do) with the x500 camera airframe (`PX4_SYS_AUTOSTART=4010`), `PX4_SIM_MODEL=gz_qav250` and
  `PX4_GZ_MODELS` pointing at `sim/gazebo/models`, then `qav250.params` as `PX4_PARAM_<name>` variables. The shared
  PX4 tree is not changed. Without `--model` everything is as before (x500).
- Drone name in Gazebo `qav250_0`; camera topic `/world/<world>/model/qav250_0/link/camera_link/sensor/camera/image`.
- `tools/model_flight.sh` and `tools/model_flight.py`: take-off, hover, square and landing, scored from PX4's log.
- `DRONE=qav250` for `tools/scene_phase6.sh` (camera topic and `camera_above_body_m=0.01` to the node, `--drone qav250_0`
  and `DRONE_CAM_OFFSET=0.08,0,0.01` to the truth bridge; `tools/actor_truth.py` reads that variable, default the
  x500's 0.12,0.03,0.242). `tools/scene_flight.sh` counts the QAV250's camera when `--model qav250` is among its options.

### Values used (all estimates)
| Value | Used | Basis |
|---|---|---|
| All-up mass | 0.73 kg: body 0.66, rotors 4 x 0.005, camera link 0.05 | Archived parts estimate 690-700 g with a 122 g 1300 mAh pack (`docs/archive/UNDER_600_BUILD.md`, section 6), with the owner's Tattu 3S 1800 mAh (about 155 g) and the AI Camera (about 10 g) |
| Motor positions | 0.0884 m from the centre on both axes (`CA_ROTOR*_PX/PY` ±0.0884) | 250 mm motor-to-motor diagonal, X layout; not measured |
| Inertia | Ixx 0.0015, Iyy 0.0023, Izz 0.0035 kg·m² | Four 32 g motors as point masses at the arm ends plus the other 0.532 kg as a 0.16 x 0.09 x 0.06 m box |
| `maxRotVelocity`, `SIM_GZ_EC_MAX1-4` | 1860 rad/s | 2000 KV x 11.1 V x 0.8 (loaded) = 17,760 rpm; FX2206-13 2000KV on 5-inch props, 3S, unconfirmed on the bought frame |
| `motorConstant` | 1.3007e-06 N/(rad/s)² | 4.5 N (459 g) per rotor at 1860 rad/s; parts estimate for a similar 2206 2000KV on 3S was 440-490 g. Thrust to weight 18.0 N / 7.16 N = 2.5 |
| `momentConstant` | 0.016 m | Kept from the x500 (no prop torque data used) |
| Rotor drag, rolling moment | 1.85e-05, 2.3e-07 | The x500's scaled by 0.23, so drag per newton of hover thrust per m/s matches the x500 |
| Motor time constants, `SIM_GZ_EC_MIN` | 0.0125 / 0.025 s, 150 rad/s | Kept from the x500 |
| Camera mount | 0.08 m forward, 0.01 m up from the centre | QAV250-like (front of the stack); the x500's is 0.12 forward, 0.03 left, 0.242 up |
| Rate gains | roll P 0.076 I 0.3 D 0.0012; pitch P 0.082 I 0.35 D 0.0012; yaw P 0.25 I 0.3 | PX4's own HolyBro QAV250 airframe (`4052_holybro_qav250`, PX4 v1.18.0), a frame of this size |
| `MPC_THR_HOVER` | 0.6 | What the model showed (below); not a flight value |

Expected hover from these numbers: 1.79 N per rotor = 1173 rad/s; PX4 maps its 0-1 motor command onto 150-1860 rad/s,
so (1173 - 150) / 1710 = 0.598. The same sum for the x500 gives 0.740.

### Flights in the Grass and trees copy, 2026-12-09 13:38-13:44 (server on the AMD card)
`bash tools/model_flight.sh scene_grass_trees qav250 30 --no-qgc` (WSL): 5 m take-off, 30 s hover, a 5 m square
(north, east, south, west, with `MAV_CMD_DO_REPOSITION`), landing; figures from PX4's log over the hover window.

| | QAV250, x500 rate gains (13:38) | **QAV250, QAV250 rate gains (13:41)** | x500, same test (13:43) |
|---|---|---|---|
| Hover throttle, PX4's estimate | 0.489 | **0.598** | 0.740 |
| Motor commands in the hover | 0.448-0.547 | 0.560-0.634 (front pair higher: the camera is forward) | 0.726-0.752 |
| Position hold, sd / largest from mean (x, y, z) | 0.056 / 0.30, 0.024 / 0.08, 0.007 / 0.02 m | **0.015 / 0.04, 0.014 / 0.04, 0.006 / 0.02 m** | 0.014 / 0.04, 0.014 / 0.04, 0.016 / 0.05 m |
| Roll / pitch sd; body rate rms roll, pitch | 1.56° / 0.24°; 89.4, 12.4 deg/s | **0.12° / 0.11°; 0.24, 0.23 deg/s** | 0.12° / 0.13°; 0.28, 0.25 deg/s |
| Square: corners reached within; largest tilt, speed | 0.06 m; 19.7°, 2.79 m/s | 0.04 m; 17.9°, 2.76 m/s | 0.05 m; 18.7°, 2.76 m/s |
| Highest motor command in the square | 1.000 | 0.649 | 0.775 |
| Real-time factor (lowest reported); camera | 1.000 (0.948); 30.0 frames per simulated and real second | **0.999 (0.968); 30.0 / 30.0** | 0.926 (0.003, one stall); 30.0 / 27.8 |

- **With the x500's rate gains the QAV250 shook:** it rolled back and forth at 89 deg/s rms and the motors hit full
  command in the square. The small frame turns about 3.8 times faster per unit of command than the x500 (estimate from
  thrust, arm length and inertia). The shaking also hid the hover throttle: 0.489 against the 0.598 the numbers give.
- **With PX4's QAV250 rate gains it is steady** and hovers at 0.598, as computed. Position hold matches the x500's.
- All three landed and disarmed. PX4 printed no errors; Gazebo printed the same `gz_frame_id` notices as for the x500.

### Phase 6 test with the QAV250, 2026-12-09 13:45-13:49: passed 1 of 1
`DRONE=qav250 BUILD=~/build/shirt_node_routes bash tools/scene_phase6.sh grass_trees 1 125` (WSL; world
`scene_grass_trees_figures`, YOLO11n at 320, colour identity; the node read
`/world/scene_grass_trees_figures/model/qav250_0/.../image`).
- Real-time factor 1.000 before and after (lowest 0.998 / 0.997); camera 30.0 frames per simulated and real second.
- **Pass:** lock at 0.0 s, worst offset 0.23, mean 0.09, switches 0, "wrong" frames 11 (under 1 s), crossings kept
  10 of 11, back views held 3 of 4, gaps re-seen within 3 s 19 of 19 (longest 1.1 s), box error 5 px, latency
  27 / 45 ms (median / 95th), detector 8.0 ms. The x500's set on this copy (11:24): 10 of 10, worst 0.24-0.26, mean 0.09.
- Logs `~/node_logs/phase6_grass_trees_qav250_20261209_1345/`.
- Afterwards (13:50) the x500 was started and stopped once through `run_sim.sh` so PX4's saved parameters hold the
  x500 values again for anyone starting PX4 another way (read back: `SIM_GZ_EC_MAX1` 1000, `CA_ROTOR0_PX` 0.13,
  `MC_ROLLRATE_P` 0.15, `MPC_THR_HOVER` 0.6). `pgrep -x px4` empty.

### What this does not show
The model flies like its estimates, not like the QAV250: the mass, thrust and inertia are guesses until the drone is
weighed and flown. Refit order: weigh it and set the mass; take the real hover throttle from the first flight logs and
fit `motorConstant` so the model hovers at the same value; set `CA_ROTOR*` and the camera mount from tape measurements.

## The AI Camera's on-camera detector: node input and model export, prepared before the camera arrives (2026-12-09)

The AI Camera (Sony IMX500) can run the person detector itself and send the boxes with each frame, which takes the detector off the Pi's processor (it uses 2.9 of the 4 cores now, measured; see `wiki/references/drone-pi4-bench-metrics.md`). Everything below was built and tested without the camera. Nothing here has run on a real AI Camera yet.

### What the camera sends, and how the node reads it
Read from the Pi's installed sources (Picamera2 0.3.31 `devices/imx500/imx500.py`) and rpicam-apps' IMX500 stage (GitHub, 2026-12-09):
- **Loading a model:** the `.rpk` file is handed to the IMX500's V4L2 sub-device as a file descriptor (control `0x00982901`) before the camera starts. Both Raspberry Pi tools warn that loading can take several minutes; frames arrive meanwhile without results.
- **Inference window:** control `0x00982900` (left, top, width, height on the 4056 x 3040 sensor). Both tools default to the whole sensor, so the 4:3 picture is squeezed into the model's square input without padding.
- **Per frame:** `CnnOutputTensor` (all outputs as floats, each in column-major order), `CnnOutputTensorInfo` (708 bytes: network name, tensor count, dimensions), `CnnInputTensorInfo` (76 bytes: input width, height, channels), plus `ScalerCrop` and `SensorTimestamp`.
- **An Ultralytics export** (`format="imx"`) has non-maximum suppression built in. It gives three outputs: boxes (x1, y1, x2, y2 in input pixels), scores and class indices. This was confirmed in Ultralytics' own reader (`nn/backends/onnx.py`, `ONNXIMXBackend`).
- **Only one model runs on the camera at a time.** It has about 8 MB for the model, and YOLO11n takes about 7.2 MB. The shirt check stays on the Pi: the colour check costs almost nothing, and the 128 px classifier measured 14.4 ms a crop on the Pi (audit finding 46).

### Code
- `node/src/vision/imx500_decode.{hpp,cpp}` (node_core, no camera library): parses the two info structures, decodes boxes, scores and classes (N x 4 or 4 x N, xy or yx order, pixels or 0-1), keeps the person class, and maps a box from the inference window through the frame's `ScalerCrop` to the node's image. With the whole sensor as the window this equals rpicam-apps' `ConvertInferenceCoordinates` without its integer rounding.
- `node/src/vision/camera_source.{hpp,cpp}` (`frame_source = camera`, built when libcamera is found): opens the camera through libcamera at 1280 x 960 YUV420 and `camera_fps`. With `imx500_network` set it first loads the `.rpk` and sets the window (`imx500_roi = full | square`). Frames carry the decoded boxes when the camera sent a result. Without `imx500_network` it is a plain camera and the Pi's own detector runs on the frames.
- `detector = camera` in the pipeline uses those boxes. Frames without a new result are skipped.
- `vision_replay` takes `frame_source=camera` with `duration_s` (and `record_video=` to keep the frames) as the first live test.
- Unit tests: 5 new (`imx_*`), 69 tests and 674 checks pass on the PC and on the Pi.
- **Pi build:** libcamera 0.5.2 found, built with no warnings. With no camera fitted: `no camera found`; with `imx500_network` set: `no IMX500 found ...`; a missing file: `imx500_network ... not found`.

### Installed on the Pi (2026-12-09, through the PC proxy)
`imx500-all` (firmware, Raspberry Pi's sample models in `/usr/share/imx500-models`, `imx500-package`, Java 17), `python3-picamera2` 0.3.31, and the full `rpicam-apps` 1.9.0. Card use went from 6.3 to 6.9 GB.

### Model export (WSL)
- `tools/imx500/setup_export_env.sh` sets up `~/venvs/imx` (Ultralytics 8.4.231, Model Compression Toolkit 2.5.1, imx500-converter 3.19.2, edge-mdt-cl 1.1.1) and a portable Temurin Java 17 under `~/opt` (no sudo in WSL).
- `tools/imx500/export_imx.py <weights.pt> <imgsz> [calibration folder]` quantizes to 8 bits. It calibrates on 300 evenly spaced training images copied to a temporary folder (never a test set). The first attempt read the pool folder in place, and Ultralytics rewrote the git-ignored `labels.cache` beside the version 3.1 and 3.2 training labels; it was already there from training, and the pool tools do not read it.
- `tools/imx500/export_all.sh` exports stock YOLO11n and the version 3.2 fine-tuned detector at 640. `tools/imx500/package_on_pi.sh` turns the export's `packerOut.zip` into `~/models/<name>/network.rpk` on the Pi.
- `tools/imx500/score_imx_video.py` scores a model on video test set 1 the camera's way: the centre 4:3 of each clip, squeezed to 640, with the exported 8-bit model run on the PC through Sony's quantizers (about 2.3 s a frame). It compares this with the float model letterboxed at the Pi's 320. Run one at a time: two at once crashed one run.
- **First attempts lost:** the first exports, with two running at once and calibrating on all 990 images, were stopped when WSL stopped answering ("Catastrophic failure"). The likely cause is Windows running low on memory: the two exports held 11.7 and 7 GB while a Blender job ran on Windows. WSL was restarted with the other sessions' agreement, and the exports now run one at a time.
- **Exported 2026-12-09** (about 630 s each on this PC):

| Model | Export folder | Camera memory | `.rpk` on the Pi |
|---|---|---|---|
| Stock YOLO11n (COCO, person = class 0), 640 | `sources/downloads/yolo/yolo11n_imx_model/` | 7.17 of 8 MB (fits) | `~/models/yolo11n_640/network.rpk`, 3.26 MB |
| Version 3.2 fine-tuned one-class person detector, 640 | `sim/shirt_render/runs/det_v3.2_a/det_416_1cls_s1/weights/best_imx_model/` | 7.12 of 8 MB (fits) | `~/models/det_v32_640/network.rpk`, 3.20 MB |

  Both have four outputs: boxes, scores, classes and an index tensor (`MultiClassNMSWithIndices`). The node reads the first three.

### Scores on video test set 1, fed the camera's way (2026-12-09)
`tools/imx500/score_all.sh`; record `tools/audit/results/2026-12-09/imx_video.txt`.
- **Method:** every fifth frame, the centre 4:3 of each clip, counting frames where the target is in view. A frame counts as found when any person box matches the target (IoU 0.3, score 0.1 or more).
- **Detection only, no tracker,** so these are higher than the track-based figures of the vision track (stock 74 / 83% there).
- **"Camera 8-bit"** is the exported model run on the PC's processor through Sony's quantizers.

| Model, input | 8-10 m | 10-12 m | 12-15 m | Fog |
|---|---|---|---|---|
| Stock, float, letterboxed 320 (the Pi now) | 92% of 276 | 95% of 478 | 95% of 41 | 61% of 75 |
| Stock, float, squeezed 640 | 94% | 98% | 100% | 89% |
| Stock, camera 8-bit, squeezed 640 | 91% | 97% | 93% | 85% |
| Fine-tuned 3.2, float, letterboxed 320 | 99% | 99% | 100% | 99% |
| Fine-tuned 3.2, float, squeezed 640 | 99% | 100% | 98% | 97% |
| **Fine-tuned 3.2, camera 8-bit, squeezed 640** | **97%** | **99%** | **98%** | **95%** |

- **Squeezing the 4:3 picture into the square does not hurt:** at 640 the float models do as well as or better than letterboxed 320.
- **8-bit on the camera costs 1-4 points** in most rows (fine-tuned: 2 at 8-10 m, 2 in fog). The fine-tuned model on the camera stays above the 90% exit at 8-12 m.
- **Beyond 15 m there are only 4 frames.** That row is left out of the table and decides nothing.
- **Owner's decision (2026-12-09): stock YOLO11n is the camera model** (`imx500_network = /home/drone/models/yolo11n_640/network.rpk` in `bench.conf`). The fine-tuned detector stays optional: the data versions may change before the camera arrives, and then it is exported again from the newest detector (`export_imx.py`, `package_on_pi.sh`).

### First test once the camera is fitted
1. Focus by hand at the follow distance (about 9 m), then lock the ring.
2. `rpicam-hello -t 10s --post-process-file /usr/share/rpi-camera-assets/imx500_mobilenet_ssd.json` checks the camera and its stock detector with Raspberry Pi's own tool.
3. `vision_replay ../../node/config/sim.conf frame_source=camera detector=camera imx500_network=$HOME/models/yolo11n_640/network.rpk truth_port=0 identity=colour duration_s=60 record_video=/tmp/cam.avi`, with someone in the blue shirt walking 5-15 m away. Then check the boxes on the recorded video with `tools/overlay_run.py`.
4. **To measure:** how long the first model load takes; results per second; whether a result arrives with the frame it was computed on or a later one (`camera_delay_s`); and the Pi's load with recording on.

## Phase 10 step 7: the shirt in Gazebo (2026-12-09)

Status: **the MPFB figures load, stand on the ground and walk in step in Gazebo. The forward lean while walking (about
33 degrees) is fixed (2026-12-09 17:27-17:45, "The lean fixed" below); the first closed-loop runs with them are in "The
test chain's Gazebo leg" at the end of this file.**

### Files
- `sim/gazebo/export_shirt_person.py`: builds one MPFB person with `sim/shirt_render/people.py` (imported, not edited)
  and exports a Gazebo figure. Stage 1 in Blender 5.3 (MPFB lives there): person, one joined mesh thinned to 12,000
  triangles, every material's colour baked (no light, processor) into one 1024 px image, face, finger and toe bones
  merged into head, wrists and feet (39 bones left, at most 4 per vertex), a new root bone `actor_root` 1 m above the
  feet, a walk and an idle keyed, glTF written. Stage 2 is started by stage 1 in Blender 4.2 (Blender 5 has no COLLADA
  export): glTF in, `meshes/walk.dae` and `meshes/stand.dae` out, plus `model.config`, `model.sdf` and `figure.json`.
  About 10 s per figure.
- `sim/gazebo/mpfb_figures.py`: swaps the stock figures in a figures world for MPFB ones and cuts each figure's path
  into walking and standing trajectories (the idle plays where the figure stays on one spot, instead of a frozen stride).
  Paths, timing and actor names (`target_blue`, `crosser_green`) are unchanged.
- `sim/gazebo/make_world.py`: new option `--people mpfb | mpfb_lookalike | mpfb_blue` (default off; world name gets
  `_<set>`; the world record gets a `people` entry).
- `tools/actor_truth.py`: an actor's trajectories are chained in order (Gazebo plays them one after another);
  `figure_sizes()` reads each MPFB figure's height and width from its `figure.json` (stock actor: 1.80 x 0.55 m).
- `tools/truth_bridge.py`: true boxes use each figure's own height and width; the target's head point too.
- `tools/scene_phase6.sh`: `PEOPLE=<set>` picks (and builds if missing) the MPFB world.
- `tools/figure_view.py` (WSL): a fixed camera with the drone camera's lens in a copy of any world, no PX4; saves
  frames and the real-time factor.
- `.gitignore`: `actor_shirt/` and `actor_mpfb_*/` are not ignored; their `build/` folders (glTF) are.

### The figures (model folders under `sim/gazebo/models/`)
| Figure (`--figure`) | Folder | Role in the renders | Body | Height (`figure.json`) | Walk loop |
|---|---|---|---|---|---|
| shirt | `actor_shirt` | target: the owner's shirt with the photo textures, khaki trousers (the camera-grid person) | 1.70 m, gender 0.5 | 1.723 m (with hair) | 2.857 m in 2.2 s |
| red | `actor_mpfb_red` | color: red long-sleeved top, cargo trousers | 1.80 m, male | 1.823 m | 3.080 m |
| lookalike | `actor_mpfb_lookalike` | blue_long_exact: the shirt's cloth and shade, no print, jeans | 1.78 m, male | 1.803 m | 3.048 m |
| blue | `actor_mpfb_blue` | blue_short: plain blue (45, 90, 185) short sleeves | 1.76 m, male | 1.783 m | 3.013 m |

Each: 12,000 triangles, one 1024 px colour image, 39 bones, `walk.dae` and `stand.dae` about 2.7 MB each. Walk:
Bandai Namco clip `dataset-2_walk_normal_018` (66-frame loop) through `Person.mocap` (head kept level,
`people.HEAD_LEVEL`), forward travel on `actor_root` along +x scaled by the leg length. Idle: a 4 s sway between two
nearby "normal" standing poses from `mocap_poses.json`. All four use the same clips, so they move alike.

### Commands
```
# Windows (Git Bash), from the repo; one Blender at a time, on the processor (check 10 GB free first)
"C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --disable-autoexec \
    --python sim/gazebo/export_shirt_person.py -- --figure shirt      # then red, lookalike, blue
# WSL
python3 -I sim/gazebo/make_world.py --layout grass_trees --figure-paths standable --people mpfb
python3 -I sim/gazebo/make_world.py --layout grass_trees --figure-paths standable --people mpfb_lookalike
python3 -I tools/figure_view.py sim/gazebo/worlds/scene_grass_trees_figures_mpfb.sdf --start 1 --seconds 24 --fps 1
PEOPLE=mpfb BUILD=~/build/shirt_node_routes bash tools/scene_phase6.sh grass_trees 10 125   # not run yet
```
Worlds built (git-ignored): `sim/gazebo/worlds/scene_grass_trees_figures_mpfb.sdf` (target: shirt; crosser: red) and
`scene_grass_trees_figures_mpfb_lookalike.sdf` (crosser: the look-alike). `mpfb_blue` (crosser: blue short sleeves) is
not built yet. The truth from `actor_truth.py` for the `_mpfb` world matches the stock figures world at 5, 20 and 40 s.

### What was seen (2026-12-09 16:48, `figure_view.py`, camera 2.74 m over the launch point facing the arc)
- Both figures appear, feet on the ground (a waypoint 1 m above the ground stands them, as for the stock actor),
  facing their way of travel, legs stepping with the path (no sliding seen at 1 frame a second). The shirt's print
  shows on the target's front and sleeves. Stills: `docs/sim-reference/gazebo-shirt-person.jpg` (target at the
  turnaround, facing the camera), `gazebo-shirt-person-closeups.jpg` (target; red crosser walking),
  `gazebo-mpfb-figures-sheet.jpg` (8 frames, 2-23 s). All 25 frames, the real-time factor and the server log:
  `sim/environments/figure_view/scene_grass_trees_figures_mpfb_1fps/`.
- Real-time factor with both MPFB figures and the camera, server on the AMD card: mean 0.999, lowest 0.996 over 24 s
  (no PX4 or drone in that world).
- **Fault: the walking figures bend forward at the waist, about 33 degrees.** Joint positions worked out from
  `walk.dae` give the head 33 degrees ahead of the hips; the same frame read from the glTF in Blender is upright. In
  the glTF all 39 bones are animated; Blender 4.2's COLLADA export writes animation for only 17 (`actor_root`, `root`,
  `spine05`, `spine03`, `spine01`, `neck01`, `head` and the main arm, leg and foot bones). The 22 left out (`spine04`,
  `spine02`, `neck02`, `neck03`, pelvis, clavicles, shoulders, the `*02` twist bones, wrists, breasts) fall back to
  their rest matrices, which drops the bend they hold. Tried without effect: the glTF importer's bone heuristics
  (BLENDER, TEMPERANCE, FORTUNE), evaluating the first frame before export, a tiny per-frame change on every key, and
  `deform_bones_only=False`. Not yet tried (next step, in this order): (1) in stage 1, after keying, **bake the walk
  so only the 17 bones carry motion**: fold each left-out bone's rotation into its nearest animated parent's child
  (or simply delete `spine04`, `spine02`, `neck02`, `neck03` and the twist bones in stage 1, weights to the parent,
  as done for the face and fingers), then check with joint positions from `walk.dae` against the glTF; (2) skip
  COLLADA and give Gazebo the glTF (`.glb`) directly (gz-common 5.9 loads it through Assimp; untested here). The
  standing idle is likely affected the same way (not checked).

### The lean fixed (2026-12-09 17:27-17:45)
- **Cause:** `Person.mocap` swings `spine04` onto the same line as `spine05`, `spine02` as `spine03`, and `neck02`,
  `neck03` as `neck01`, so each of the four keeps one constant bend relative to its parent in every frame. Blender
  4.2's COLLADA exporter leaves out every bone whose pose does not change over the action (its `keep_flat_curves`
  option is off by default): the four bent ones plus 18 that stay at rest (pelvis, clavicles, twist bones, wrists, and
  so on). Gazebo then uses the rest matrices for the four, their bends are lost, and the upper body leans 22-29 degrees
  further forward than keyed.
- **Fix** (`export_shirt_person.py`, stage 2 only): `keep_flat_curves=True`, and the one constant animation that
  option adds for the armature object itself is cut from the file. Left in, that block made Gazebo take the object as
  the skeleton's root for `interpolate_x`, so the walk loop's forward travel was no longer taken out and the figures ran
  up to 1.5 m ahead of or behind their scripted path. Re-export of all four figures from the existing glTF: about 1 s
  each (`blender 4.2 -b --python sim/gazebo/export_shirt_person.py -- --figure <name> --stage dae`, with `OCIO` unset).
- **Check** (`tools/figure_pose_check.py <model folder> [--kind walk|stand]`, new: joint positions from the COLLADA
  file, as Gazebo plays it, against the glTF that Blender keyed). Before: 17 of 39 joints animated, the root-to-head
  line leaning 32.5-40.3 degrees (median, walk) against 10.8-11.7 in the glTF, joints up to 0.34 m apart. After: 39 of
  39 animated, the same lean as the glTF (walk 10.8-11.7 degrees, stand 7.7-8.5), largest joint gap under 0.05 mm, in
  all four figures and both animations. The 8-12 degrees left is the skeleton's own posture (the top of the neck sits
  ahead of the hip joint), as in the renders. Outputs: `tools/audit/results/2026-12-09/figure_pose/`
  (`before_*.json`, `after_*.json`).
- **In Gazebo** (`figure_view.py`, same world and times as the 16:48 run, server on the AMD card, real-time factor
  1.000): the figures walk upright (`docs/sim-reference/gazebo-mpfb-lean-fix.jpg`, before above, after below), and the
  red crosser's position in the picture matches `actor_truth.py` as closely as before the fix (within 4-36 px of the
  projected hips at 6-24 s). Frames: `sim/environments/figure_view/scene_grass_trees_figures_mpfb_1fps_fixed/`.

### Not done
- Phase 6 runs with the MPFB figures (colour identity and classifier identity): not run. Commands above; for the
  classifier add `identity=classifier classifier_model=<NCNN folder>`.
- The 128 px classifier for the node: the newest 128 px model of the vision track is `cls_v3.2_a_128` (seed 1, as
  `video_eval.py` and the flight scoring use; `sim/shirt_render/runs/audit/scoreboard/cls_v3.2_a_128/seed1/weights/best.pt`).
  It has no NCNN export yet (only version 3.1 has, `sources/downloads/yolo/ncnn/shirt_cls_v3.1_a/`). Export on Windows
  with Ultralytics `YOLO(best.pt).export(format="ncnn", imgsz=128)` and check `classifier_classes` against the
  model's class order before use. The vision track carries 192 px forward, but the node still crops at 128 px.
- A smooth recording (only 1 frame a second was saved): `figure_view.py --fps 10` (about 3.7 MB a frame).

### Pitfalls
- **Blender 4.2 started from Blender 5.3** inherits 5.3's `OCIO` setting and fails to load its colour config; the
  script removes `OCIO` from stage 2's environment.
- **glTF keys are in seconds:** set the 4.2 scene to 30 fps before importing, or the 66-frame loop comes in as 53 frames.
  The 4.2 importer also adds a bone-shape sphere mesh; the script removes it.
- **Gazebo actor format:** the skin and the "walking" animation come from `walk.dae`, "standing" from `stand.dae`
  (same skeleton names: the armature object is named after the model in both). Gazebo plays an actor's trajectories in
  order, each timed from its own start; `interpolate_x` reads the root joint's x travel to time the walk, so the walk
  keeps its forward travel on `actor_root` (2.86-3.08 m a loop) instead of walking in place.
- **Scale and placement:** transforms are applied in stage 1 (armature and mesh identity, metres), the body faces -y
  at rest and is turned to +x by the walk itself (the clip's points are turned before `Person.mocap`, which turns the
  hips onto them and expects a body facing -y at rest). `actor_root` sits 1 m above the feet, so the
  1 m waypoint height that `make_world.py` and the truth assume still holds.
- **Truth boxes:** the MPFB figures are 1.72-1.82 m tall and 0.66-0.73 m wide (arms out to the sides) against the
  stock 1.80 x 0.55 m; `truth_bridge.py` now takes each figure's size from `figure.json`. `person_height_m` in
  `node/config/sim.conf` (1.8, used for the follow range) is not changed.
- `make_world.py` and `scene_phase6.sh` are edited by several sessions: the `--people` change is a handful of lines plus
  the separate `mpfb_figures.py`.

## Tuned detector and camera noise (2026-12-09)

Session 16:25-17:05, wrapped up on the owner's word before any closed-loop flight. Everything below is replay or
offline; **no Gazebo flight was flown with the tuned detector or with noise.** Gazebo frames are not used to tune
perception: the Gazebo rows are a property of the copies (the fine-tuned detector never saw Gazebo's figures).

### Models (exported 16:30-16:39 on the Pi, the same way as the stock model)
The stock `yolo11n_320_ncnn_model` was made on the Pi by `tools/pi_bench/run_bench.sh`: Ultralytics 8.4.227 in
`~/venvs/yolo`, `YOLO(pt).export(format="ncnn", imgsz=S)` (ncnn and pnnx 20261020). The new ones were made the same way
(`~/bench/models/` on the Pi, logs `export_det_v32.log`, `export_640_cls.log`) and copied to
`sources/downloads/yolo/ncnn/` (git-ignored):

| Folder | What | Classes |
|---|---|---|
| `det_v32ft416_320_ncnn_model` | `sim/shirt_render/runs/det_v3.2_a/det_416_1cls_s1/weights/best.pt` at 320 | 1 ("item" = person) |
| `det_v32ft416_640_ncnn_model` | the same at 640 (the AI Camera's input size, float) | 1 |
| `yolo11n_640_ncnn_model` | stock YOLO11n at 640 (the owner's camera model, float) | 80 (person = 0) |
| `shirt_cls_v3.2_a_128_s1_ncnn_model` | shirt classifier `runs/audit/scoreboard/cls_v3.2_a_128/seed1/weights/best.pt` at 128 (the newest 128 px model; seed 1 is the one the flight playback used) | cant_tell, not_target, target |

### Node changes
- **One-class models need no change:** the detector reads output row 4 (class 0); a one-class export has exactly rows
  0-4. Noted in `node/src/vision/detector.hpp`.
- **New key `detector_resize = letterbox | squeeze`** (default letterbox, so nothing changes for existing configs).
  `squeeze` stretches the whole picture into the square with no padding, as the AI Camera does with its whole sensor
  as the window (`imx500_roi = full`); boxes are mapped back with separate x and y scales. Files:
  `node/src/vision/detector.{hpp,cpp}`, `node/src/vision/pipeline.{hpp,cpp}` (the vision description line now ends in
  the resize mode).
- Built in a separate WSL build folder so other sessions' binaries were not replaced: `~/build/shirt_node_dettune`
  (Ninja, `CMAKE_PREFIX_PATH=/home/user/opt/mavsdk/usr;/home/user/opt/ncnn`, as `shirt_node_routes`). node_tests 69
  tests, 674 checks, 0 failed. **`~/build/shirt_node_routes` does not have `detector_resize` yet:** pass
  `BUILD=~/build/shirt_node_dettune` or rebuild it.

### How the replays were scored
- `tools/node_det_compare.py` (new, Windows python): `videoset-avi OUT [--crop43]` writes one MJPG video per clip of
  video test set 1 (read only; `--crop43` keeps the centre 4:3, the camera's picture shape, as
  `tools/imx500/score_imx_video.py` does); `score CLIP VISION_CSV OUT_JSON [--crop43]` scores one replay; `table DIR`
  sums them. `tools/node_det_compare.sh` (new, WSL) runs `vision_replay` with `node/config/sim.conf`'s phase 6 settings
  on several videos with one detector/identity setup (the same call as `tools/flight_score.sh`).
- **Recall** = frames where the truth shows the target (video_eval's rule: at least 150 visible pixels) in which the
  node has a track matched to a detection that frame (`matched = 1`) overlapping the target's visible box by IoU 0.3.
  So it is the detector as the tracker uses it (a detection below the tracker's new-track score that never becomes a
  track counts as a miss). Split by distance and by view (heading to the camera: front up to 60 deg, side 60-110, back
  beyond). Lock measures are `video_eval.measure`, as `tools/flight_score.py score-replay`.
- Setups (detector x identity): `stock320` = the Pi's fallback (stock, letterboxed 320, today's default);
  `tuned320` = det_v3.2_a letterboxed 320; `stock640sq` = the camera path emulated (stock float at 640, squeezed);
  `tuned640sq` = det_v3.2_a the camera way. Identity `colour` (sim.conf) or `classifier` (v3.2_a_128 seed 1, 128 px).
  The camera itself runs the 640 model in 8 bits; that cannot run in real time on the PC (2.3 s a frame through Sony's
  quantizers), so float stands in for it. On video test set 1 the 8-bit version scored 1-4 points below float
  (table in "The AI Camera's on-camera detector" above).
- Commands (the driver used is `det/det_replays.sh` in the session scratch folder; one call per set and setup):
  ```
  python -I tools/node_det_compare.py videoset-avi sim/shirt_render/runs/node_det_2026-12-09 [--crop43]      # Windows
  N=/mnt/g/DroneProject/sources/downloads/yolo/ncnn; O=/mnt/g/DroneProject/sim/shirt_render/runs/node_det_2026-12-09
  bash tools/node_det_compare.sh $O/logs/videoset_43 tuned640sq_classifier $O/avi43/*.avi --     detector_model=$N/det_v32ft416_640_ncnn_model detector_size=640 detector_resize=squeeze     identity=classifier classifier_model=$N/shirt_cls_v3.2_a_128_s1_ncnn_model classifier_size=128   # WSL
  python -I tools/node_det_compare.py score <clip folder> <run_*_vision.csv> <set>__<setup>__<clip>.json [--crop43]
  python -I tools/node_det_compare.py table sim/shirt_render/runs/node_det_2026-12-09/results
  ```
- Detector time in these replays (PC, three replays at once, median per frame): 320 px 13-15 ms, 640 px 42-50 ms.
- Outputs (git-ignored): `sim/shirt_render/runs/node_det_2026-12-09/` (`avi/`, `avi43/` clip videos; `logs/<set>/<setup>/<clip>/run_*_vision.csv`;
  `results/<set>__<setup>__<clip>.json`; `table.md`, the full tables with every clip; `gazebo_0940/`, `gazebo_1039/` the
  Pine Ridge clips made by `flight_score.py clip-from-gazebo`).

### (a) Video test set 1, full frames (16:9), node replay, 320 px
Frames with the target in view: 8-10 m 1376, 10-12 m 2389, 12-15 m 232, >15 m 86, front 2193, side 351, back 1539 (all 4083)

| detector | recall, all | 8-10 m | 10-12 m | 12-15 m | >15 m | front | side | back | fog clips | lock, classifier: locked share / back views / wrong-lock events | lock, colour: the same |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stock, 320 letterbox (Pi fallback) | 80% | 79% | 86% | 56% | 23% | 82% | 70% | 80% | 5% | 0.75 / 0.62 / 6 (1.8 s) | 0.50 / 0.97 / 7 (7.1 s) |
| tuned 3.2, 320 letterbox | 98% | 99% | 99% | 100% | 33% | 98% | 95% | 99% | 100% | 0.87 / 0.64 / 1 (1.6 s) | 0.53 / 1.00 / 0 (0.0 s) |

Lock columns: share of target-visible frames locked on the target (mean over clips) / share of back-view time held while the lock is owed / wrong-lock events (their total seconds). Identity does not change recall (same detector and tracker), so recall is given once.

The stock 320 figures agree with the Python runner's (finding 49: 74% at 8-10 m, 83% at 10-12 m; here 79%, 86%) and the
tuned ones with `tools/audit/results/2026-12-09/det_v32.txt` (100 / 98 / 100%). The colour check cannot lock in the
clips with blue look-alikes (cross_blue, group, group_rain: rival rule) or on walk_away (the shaded shirt reads as
"can't tell" in the colour check), so the classifier rows are the ones to read for locks.

### (a') Video test set 1, centre 4:3 (the camera's picture), all four detectors
Frames with the target in view: 8-10 m 1376, 10-12 m 2389, 12-15 m 223, >15 m 34, front 2166, side 351, back 1505 (all 4022)

| detector | recall, all | 8-10 m | 10-12 m | 12-15 m | >15 m | front | side | back | fog clips | lock, classifier: locked share / back views / wrong-lock events | lock, colour: the same |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stock, 320 letterbox (Pi fallback) | 89% | 89% | 93% | 52% | 59% | 90% | 88% | 87% | 26% | 0.76 / 0.54 / 2 (0.2 s) | 0.54 / 0.96 / 18 (4.1 s) |
| tuned 3.2, 320 letterbox | 99% | 99% | 100% | 93% | 74% | 99% | 98% | 99% | 100% | 0.88 / 0.66 / 2 (5.2 s) | 0.61 / 1.00 / 1 (0.1 s) |
| stock, 640 squeezed (camera path, float) | 97% | 94% | 99% | 95% | 74% | 96% | 94% | 99% | 87% | 0.88 / 0.66 / 6 (1.3 s) | 0.53 / 1.00 / 2 (0.3 s) |
| tuned 3.2, 640 squeezed (camera way, float) | 99% | 99% | 100% | 91% | 74% | 99% | 98% | 99% | 98% | 0.88 / 0.66 / 2 (5.1 s) | 0.67 / 1.00 / 0 (0.0 s) |

- At 8-12 m (the follow runs flew 7.2-11.4 m behind) every setup except stock 320 finds the target in 94-100% of frames; stock 320 is 89-93% on the 4:3 crop and 79-86% on full frames.
- Squeezing 4:3 into the square at 640 lifts the stock model from 26% to 87% in fog and from 52% to 95% at 12-15 m; the tuned model is 98-100% in fog either way.
- With the classifier, locks are the same for the three better detectors (0.88 of visible frames); back views (0.66) are the lock rule's known limit (audit findings 33 and 44), not the detector's.

### (c) Gazebo recordings replayed (run 1 videos of the Pine Ridge sets, every second frame; Grass and trees for comparison)
Clips: `~/node_logs/phase6_pine_ridge_20261209_0940/run1/run1.avi` (plain copy, refit paths), `..._1039/run1/run1.avi`
(light copy; in both run 1 never reached Offboard, so the target stayed under 8 m away), and the Grass and trees
flight recording `sim/flights/grass_trees_flight1/gazebo_run/run1.avi` (its clip `score_gazebo/set/clips/gazebo`).
All targets were under 10 m, so the distance split has one or two rows.
**Pine Ridge plain (09:40 run 1):** Frames with the target in view: <8 m 431, front 107, side 157, back 167 (all 431)

| detector | recall, all | <8 m | front | side | back | lock, classifier: locked share / back views / wrong-lock events | lock, colour: the same |
|---|---|---|---|---|---|---|---|
| stock, 320 letterbox (Pi fallback) | 63% | 63% | 83% | 22% | 87% | 0.00 / - / 0 (0.0 s) | 0.81 / 0.88 / 1 (0.2 s) |
| tuned 3.2, 320 letterbox | 99% | 99% | 97% | 99% | 100% | 0.00 / - / 0 (0.0 s) | 0.86 / 0.86 / 11 (7.5 s) |
| stock, 640 squeezed (camera path, float) | 67% | 67% | 79% | 25% | 99% | 0.00 / - / 0 (0.0 s) | 0.80 / 0.85 / 0 (0.0 s) |
| tuned 3.2, 640 squeezed (camera way, float) | 97% | 97% | 96% | 95% | 100% | 0.00 / - / 0 (0.0 s) | 0.99 / 1.00 / 10 (1.3 s) |

**Pine Ridge light (10:39 run 1):** Frames with the target in view: <8 m 298, front 101, side 60, back 137 (all 298)

| detector | recall, all | <8 m | front | side | back | lock, classifier: locked share / back views / wrong-lock events | lock, colour: the same |
|---|---|---|---|---|---|---|---|
| stock, 320 letterbox (Pi fallback) | 80% | 80% | 91% | 45% | 88% | 0.00 / - / 0 (0.0 s) | 0.88 / 1.00 / 1 (0.1 s) |
| tuned 3.2, 320 letterbox | 100% | 100% | 100% | 98% | 100% | 0.00 / - / 0 (0.0 s) | 0.94 / 0.93 / 1 (0.3 s) |
| stock, 640 squeezed (camera path, float) | 100% | 100% | 99% | 100% | 100% | 0.00 / - / 0 (0.0 s) | 0.99 / 1.00 / 0 (0.0 s) |
| tuned 3.2, 640 squeezed (camera way, float) | 99% | 99% | 97% | 100% | 100% | 0.00 / - / 0 (0.0 s) | 0.98 / 1.00 / 3 (1.4 s) |

**Grass and trees (11:30 flight recording; the stock set passed 10 of 10 live):** Frames with the target in view: <8 m 352, 8-10 m 753, front 211, side 455, back 439 (all 1105)

| detector | recall, all | <8 m | 8-10 m | front | side | back | lock, classifier: locked share / back views / wrong-lock events | lock, colour: the same |
|---|---|---|---|---|---|---|---|---|
| stock, 320 letterbox (Pi fallback) | 97% | 100% | 96% | 100% | 96% | 98% | 0.00 / - / 0 (0.0 s) | 0.99 / 0.99 / 5 (0.5 s) |
| tuned 3.2, 320 letterbox | 100% | 100% | 100% | 100% | 100% | 100% | 0.00 / - / 0 (0.0 s) | 0.95 / 1.00 / 2 (0.1 s) |
| stock, 640 squeezed (camera path, float) | 99% | 100% | 99% | 100% | 98% | 100% | 0.00 / - / 1 (0.1 s) | 0.99 / 1.00 / 1 (0.1 s) |
| tuned 3.2, 640 squeezed (camera way, float) | 100% | 100% | 100% | 100% | 100% | 100% | 0.00 / - / 1 (0.1 s) | 1.00 / 1.00 / 1 (0.1 s) |

- The stock 320 numbers reproduce the earlier finding (plain copy, 100-160 px: 21% here, 21.6% in the live logs).
- The classifier never locks on Gazebo's stock figures (they do not wear the shirt); that is expected and says nothing
  about the classifier. The MPFB figures (`PEOPLE=mpfb`, "Phase 10 step 7" above) are the figures to use for it.
- With colour identity the tuned detector logged more short wrong-lock events in the plain Pine Ridge clip (10-11
  events, 1.3-7.5 s) than the stock one (0-1). Not looked into; could be boxes on the trunk shapes taking the colour
  check. Check this in the closed-loop run.

### Camera noise in Gazebo: tried, no effect on this PC (16:44-16:56)
- Made a copy of PX4's `mono_cam` with `<noise><type>gaussian</type><mean>0</mean><stddev>S</stddev></noise>` in its
  `<camera>` (PX4 tree not edited), put first on `GZ_SIM_RESOURCE_PATH` so `x500_mono_cam`'s `model://mono_cam`
  include finds it; the server log confirms the copy was loaded (its path appears in the SDF warning about
  `gz_frame_id`), and `gz sdf -p` keeps the noise block.
- **The noise never shows in the picture.** Stills from the Grass and trees figures world at stddev 0, 0.01 and 0.02
  (drone on the ground, AMD card) and from a private test world (partition `noisetest`, a static camera over a flat
  plane, verbose 4) on the AMD and on the NVIDIA card: the high-pass spread on flat ground is 0.14-0.15 of 255 levels
  with stddev 0.02 (about 5 levels expected). No error or warning about the noise pass in the log. Installed:
  gz-sensors 8.4.0, gz-rendering 8 (ogre2; its `gaussian_noise` material and GLSL files are present), sdformat 14.9,
  Mesa 26.2.8 d3d12. Gazebo's source sets the pass only for a gaussian noise with a non-zero mean or stddev, which
  this is; why it has no effect here was not found.
- So the run_sim.sh option was taken out again (no edits left in `run_sim.sh` or `scene_phase6.sh`) and no stills were
  added to `docs/sim-reference/` (they would show no difference). The noise copy generator and the test world are in
  the scratch folder (`det/det_make_noise_cam.py`, `det/noise/noisetest.sdf`, `det/noise/noisetest.sh`) if someone
  wants to retry after a Gazebo update.
- **Not done:** the Grass and trees phase 6 set with noise. The way to do it without Gazebo's pass: add the noise in
  the node after a frame arrives (a simulation-only key such as `sim_noise_sd` in levels of 255, a few precomputed
  noise frames cycled so it costs little), then `bash tools/scene_phase6.sh grass_trees 10 125 sim_noise_sd=3` and
  `=6` (about 0.012 and 0.024 of full scale; small real sensors in daylight are around this, an estimate). The
  propeller stays in view.

### Not done (the next steps, in order)
1. Closed-loop Pine Ridge phase 6 with the camera-path detectors (`pgrep -x px4` empty and `free -g` at least 6 GB
   first). With the stock figures and colour identity, as the earlier sets:
   `BUILD=~/build/shirt_node_dettune bash tools/scene_phase6.sh pine_ridge 10 125 detector_model=/mnt/g/DroneProject/sources/downloads/yolo/ncnn/yolo11n_640_ncnn_model detector_size=640 detector_resize=squeeze`
   and the same with `det_v32ft416_640_ncnn_model` (the tuned one) and with `det_v32ft416_320_ncnn_model
   detector_size=320 detector_resize=letterbox`. Stock 320 letterboxed was 0 of 10 there (09:26, 09:40).
2. The same with the MPFB figures and the classifier as the Pi would run it: add `PEOPLE=mpfb` in front and
   `identity=classifier classifier_model=/mnt/g/DroneProject/sources/downloads/yolo/ncnn/shirt_cls_v3.2_a_128_s1_ncnn_model classifier_size=128`.
3. Camera noise through the node (above).

## Better-looking Gazebo copies (2026-12-09)

Asked for by the owner: the copies should look more like the places they copy, at full real-time speed on the AMD card. The trees are drawn with textured meshes exported from the Blender tree scenes (phase 10 step 3) and the ground gets a texture; the collision shapes stay the plain ones, so the copy check and the flights above still hold. A look option, default off, like `--look light`.

### Tree models (`sim/gazebo/export_trees.py`, Blender 5.3 on the processor)
```bash
# Windows (Git Bash), one Blender at a time; nothing is saved to the scene
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --disable-autoexec sim/environments/grass_trees/scene.blend --python sim/gazebo/export_trees.py -- --object birchtree1 --model tree_birch --size 2048
... --object oaktree2 --model tree_oak --size 2048
... --object oaktree1 --model tree_oak_bare --size 2048 --drop "leaves|branches"      # bare-branch winter tree
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --disable-autoexec sim/environments/pine_ridge/scene.blend --python sim/gazebo/export_trees.py -- --object TREE.037 --model tree_pine --size 2048
```
Each tree gets one new UV layout (smart projection, no island margin: thousands of leaf cards) and one 2048 px RGBA texture baked by Cycles (colour from the diffuse colour pass, alpha from a second bake of each material's alpha; 1 for bark). The model's origin is the trunk's foot. Output, not in git: `sim/gazebo/models/<model>/` (OBJ, MTL, PNG, `model.sdf`, `export.json`). 3.6 to 9.9 s each.

| Model | From | Triangles | Height |
|---|---|---|---|
| `tree_birch` | Grass and trees, `birchtree1` (a clump of three trunks) | 63,556 | 9.66 m |
| `tree_oak` | Grass and trees, `oaktree2` | 22,120 | 10.25 m |
| `tree_oak_bare` | Grass and trees, `oaktree1`, leaf-card materials left out | 12,029 | 9.81 m |
| `tree_pine` | Pine Ridge, `TREE.037` | 70,661 | 10.33 m |

- Gazebo ignores an MTL's `map_d`, so the leaf cards first drew as black squares. A `<material>` with a PBR `albedo_map` (the RGBA PNG) and `double_sided` cuts them out; `export_trees.py` writes that into `model.sdf`, and the copies use the same material.
- No Winter Forest tree was exported: each is a trunk with about 120 branch sprays of 270,000 to 510,000 faces each. The bare oak stands in for them.

### Speed with the real models (`tools/tree_fps.py`, WSL)
```bash
python3 -I tools/tree_fps.py --models tree_birch,tree_oak,tree_oak_bare,tree_pine --trees 50,100,200 --seconds 20
```
Its own partition (`treefps`), server on the AMD card (`GALLIUM_DRIVER=d3d12`, read back from the server's environment), no PX4; a fixed camera with the drone camera's settings (1280 x 960, 30 Hz) 2.5 m up among trees spread over 80 x 80 m, Poly Haven ground, sun with shadows. 20 s measured after the first frame.

| Trees | Triangles (about) | Real-time factor | Camera frames per real second | Server memory |
|---|---|---|---|---|
| 50 | 2.1 million | 1.000 | 30.0 | 536 MB |
| 100 | 4.2 million | 1.000 | 30.0 | 701 MB |
| 200 | 8.4 million | 1.000 | 30.0 | 1,036 MB |

The same counts of plain trunk-and-crown cylinders: 1.000 and 30.0 at all three (2026-12-08).

### The look option (`make_world.py --look textured`)
```bash
python -I sim/gazebo/make_world.py --layout pine_ridge --look textured     # writes worlds/scene_pine_ridge_textured.sdf
bash sim/gazebo/run_sim.sh --world scene_pine_ridge_textured --headless --no-qgc   # WSL
```
`TEXTURED` in `make_world.py` says, per scene, which model stands for which tree (scaled to the layout tree's height, stood on its first trunk, turned by the golden angle from its neighbour), how far from the search box trees get a model (`within`; farther ones keep their plain shapes), the ground (a Poly Haven texture repeated every 4 m, a flat colour, or the layout's own top-down render) and flat colours for the shapes still drawn plain. Meshes go to `sim/gazebo/models/look_<scene>/`; the plain world and its meshes are not touched.

| Copy | Trees drawn as | Ground | Real-time factor, camera (server only, camera drone at the launch point, 15 s) |
|---|---|---|---|
| Grass and trees | 10 `tree_oak`, 5 `tree_birch` | Poly Haven `leafy_grass`, tinted green | 1.006, 30.0 per real second |
| Pine Ridge | 213 `tree_pine` | Poly Haven `forrest_ground_01` | 0.974, 29.3 |
| Winter Forest | 390 `tree_oak_bare` (within 10 m of the search box); 3,109 farther trees plain, coloured bare-wood brown; snow lumps white | flat snow colour | **0.677, 20.3: not real time** |
| City | no trees; boxes coloured concrete grey | the layout's top-down render (roads, lines, lots) | 1.001, 29.9 |

- Stills from the drone camera, plain against textured, at three of the copy check's poses: `docs/sim-reference/grass_trees-plain-vs-textured.jpg`, `pine_ridge-plain-vs-textured.jpg`, `winter_forest-plain-vs-textured.jpg`, `city_day-plain-vs-textured.jpg` (made with `tools/copy_stills.py <scene>` in WSL, then `python -I tools/copy_stills.py <scene> --sheet --out ...` on Windows).
- The Poly Haven grounds on disk are all brownish; the lawn gets a green tint. The pines are all one model, scaled.

### Not finished
- **Winter Forest textured does not hold real time** (0.677 with only the camera drone; the plain copy flew at 1.000). The 390 bare oaks (about 4.7 million triangles, most of them thin branches) and their shadows are the likely cost; not measured apart. Next to try: `"within": 0` or a smaller number for `winter_forest` in `TEXTURED`, or no shadows from the tree visuals, then `python -I sim/gazebo/make_world.py --layout winter_forest --look textured` and the same server-only measurement.
- No PX4 flight has been flown in a textured copy yet. Once the world file exists, `bash tools/scene_flight.sh pine_ridge_textured 40 --server-gpu --no-qgc` (WSL) should fly it (the script starts `scene_<name>`, and `run_sim.sh` only builds a world that is missing); not run.
- City's buildings are plain grey boxes: no facade texture on disk.

## The Gazebo leg of the iteration loop: how to run it

The closed-loop sets of the iteration loop (stations 5 and 6; the loop itself is the wiki page
`wiki/projects/drone/plan/iteration-loop.md`). This section is the how-to. What each run of it found is not written
here: every round has a page of its own under `wiki/projects/drone/rounds/` (index `rounds.md`; the first one, R001, is
the baseline with the models of 2026-12-09).

### Commands
```bash
# WSL; one PX4 at a time (the driver skips a set while another PX4 runs)
BUILD=~/build/shirt_node_chain bash tools/chain_gazebo_leg.sh ~/node_logs/chain_<stamp> [set ...]   # background
bash tools/chain_gazebo_score.sh ~/node_logs/chain_<stamp>          # per set: split review, run table, flown viewpoints
python3 -I tools/audit/gazebo_lock_review.py --split [--json out.json] <log folder>
python3 -I tools/flown_viewpoints.py out.json <follow log folder> [...]
```
`chain_gazebo_leg.sh` runs the sets one after another, each under a time limit, checks for a running PX4 and for 6 GB
free first, and writes `manifest.tsv` (start, end, seconds, status, log folder). `gazebo_lock_review.py --split` pools
a set's runs from Offboard to the end of tracking and splits the time with the target in view by its true distance and
by view (front up to 60 degrees, side 60-110, back beyond): seen (a matched track on the target), lock on the target,
lock on someone else, no lock, and the classifier's top answer on the target's track.

### Camera noise in the node (`sim_noise_sd`, added 2026-12-09)
Gazebo's own camera noise did not show on this PC ("Camera noise in Gazebo" above), so the node adds it:
`node/src/vision/sim_noise.{hpp,cpp}` draws Gaussian noise once into a 4 Mi-sample table, and each processed frame
gets one pass of additions from a random place in it (saturating at 0 and 255), before the detector, the classifier
and `record_video` see the frame. Keys `sim_noise_sd` (levels of 255; default 0, which leaves the frame untouched) and
`sim_noise_seed` (default 1); simulation only. Two unit tests (frame unchanged at 0; spread 5.7-6.3 at sd 6 on a
frame-sized buffer, saturation, same seed same noise). End-to-end check (`vision_replay` on the 798-frame recording of
gt_cam640 run 1, 18:26): the recorded frames differ from the noise-free replay by 0.9 levels (rms) at sd 3 and 3.2 at
sd 6; the recording's MJPG compression smooths part of what the detector got. Picture:
`docs/sim-reference/node-camera-noise.jpg` (sd 0, 3, 6, zoomed). The levels are estimates, not the AI Camera's.

### Flown-viewpoint export (`tools/flown_viewpoints.py`, added 2026-12-09)
For candidate 5 in `docs/DATA_POOLS.md` (the test chain's step 5); tool only, no generator reads it yet. From the
node's logs (`run_<stamp>.csv` and its `_vision.csv`), one sample per processed frame while tracking, weighted by the
time to the next (at most 0.5 s): the target's true distance and facing from the truth column, the camera's height
above the target's feet from where the true feet project in the picture (level camera, fx 539.94), the person's
motion along the line of sight from the node's own follow fit (`target_along_m_s`: away above 0.3 m/s, toward below
-0.3, across between), and the node's range error. Runs that flew 20 m or more count as follow, the rest as hover.
Output: quantiles, one-dimensional shares, and a joint table distance x camera height x facing (the three things the
stills' camera search draws) as shares of tracking time.

Run on the earlier follow logs (colour identity, which never drops the lock on a back view):

| Logs | Runs | Target in view | Distance p5 / p50 / p95 | Camera height p5 / p50 / p95 | Views front / side / back | Person moving away / toward / across |
|---|---|---|---|---|---|---|
| `lock_pfx_follow_20261209_0035_fixed` (finding 75's five runs) | 5 follow | 899 s | 7.2 / 9.9 / 11.6 m | 4.7 / 5.1 / 5.6 m | 4% / 16% / 80% | 66% / 6% / 28% |
| `follow_pi`, `follow_pi2` ... `follow_pi5` | 12 follow, 4 hover | 2,154 s | 7.1 / 9.7 / 11.2 m | 4.7 / 5.1 / 5.6 m | 2% / 19% / 80% | 67% / 5% / 28% |

- The distances and the motion shares agree with finding 75 (7.2 / 9.7 / 11.4 m from the node's own range; 66% / 6%
  / 28%). **The camera height does not:** finding 75 read 2.5 m from `sim.conf`'s `hold_alt_m`, but `follow_test.sh`
  flies the follow at 5 m (`takeoff_alt_m=5 hold_alt_m=5`), so the camera was about 5.2 m up; the export measures 5.1 m
  (median), the drone's few degrees of forward pitch taking a little off.
- With the person walking away the view is the back 98% of the time; walking toward, side 62% and front 37%; across,
  back 55% and side 40%. The most common cell is 9-10 m away, camera 5-6 m up, facing 150-180 degrees (18% of the time).
- Outputs: `tools/audit/results/2026-12-09/flown_viewpoints_lock_pfx_follow.json`, `flown_viewpoints_follow_pi.json`.

## One camera, one height, one follow distance: the shared flight profile

The camera, the flight height and the follow distance come from one file, and one command checks that every place
agrees. Why, and what it replaced: round R002 and the follow goal (`wiki/projects/drone/rounds/`,
`wiki/projects/drone/plan/follow-goal.md`).

### Files and commands
- `sim/flight_profile.json`: the camera (lens, picture size, tilt), the wearer's height, the hover height, and the
  follow distance. `goal` names the working distance, `r25`: 2.5 m behind at 2 m up (the owner wants one close follow,
  set once: `wiki/projects/drone/plan/follow-goal.md`). The other entries under `rungs` (`r9` 9 m behind at 5 m, the
  phase 8A follow; `r6`, `r4`, `r3`, `r2`) are test points for the simulator, each with the band and the floor it is
  scored against; plus the node limits used at the near distances.
- `tools/flight_profile.py`:
```bash
python3 -I tools/flight_profile.py --show      # the camera and each rung's geometry worked out
python3 -I tools/flight_profile.py --sync      # write the Gazebo camera model and the node config values
python3 -I tools/flight_profile.py --check     # every place that must agree; exit 1 on a mismatch
python3 -I tools/flight_profile.py --node-args follow --rung r25 --limits near --figure mpfb  # settings for the node
```
- To change the camera, a height or a distance: edit the JSON, run `--sync`, run `--check`, fly the baseline sets again
  (a changed instrument is a round of its own: `wiki/projects/drone/plan/iteration-loop.md`).

### What reads it
| Place | What it takes | How |
|---|---|---|
| The drone's camera in Gazebo (x500 and QAV250) | lens, picture size, tilt | `--sync` writes `sim/gazebo/camera_models/mono_cam/` (PX4 v1.18.0's `mono_cam` with those three values); `run_sim.sh` puts that folder first on Gazebo's model path, so both drone models, which include `model://mono_cam`, get it under the same model and topic names. `run_sim.sh --camera stock` leaves it out |
| The node (`node/config/sim.conf`, `bench.conf`) | `camera_fx`, `camera_pitch_deg`, the picture size, the hover height, the goal's follow distance and the goal's limits (`follow.near_limits`: turn rate, speeds, braking room, the height from the picture) | `--sync` writes the values; `--check` compares. Since 2026-12-10 the limits are written too: before, the files held the goal's distance with the limits set for 9 m |
| The Pi's own copy of the node (`~/node_src`) | everything the node reads: both config files and the source | `python -I tools/flight_profile.py --check-pi` compares them with this repo over ssh (skipped when the Pi does not answer); `bash tools/pi_node_sync.sh` copies the node there, builds it, runs its unit tests and compares. Run it after any change to `node/` or the profile |
| `node/tests/follow_test.sh` | the rung's distance and height, and its band and floor for the score | `RUNG=r9` (default) ... `RUNG=r2`; `NEAR=1` (or `LIMITS=near`) passes the goal's limits, nothing passes the 9 m limits (`follow.far_limits`), `LIMITS=config` passes none so the config file's own apply; `FIGURE=mpfb` the figure's height |
| `tools/scene_phase6.sh` | the camera and the hover height | `--node-args track` |
| `tools/actor_truth.py`, `tools/truth_bridge.py` | lens and tilt for the true boxes | `flight_profile.camera()`; the truth column's distance is now along the drone's nose |
| `tools/flown_viewpoints.py`, `tools/figure_view.py` | lens and tilt | the same |
| `tools/score_follow.py` | the rung's band and floor | passed in by the follow test; the band is judged from the moment the drone first has the target inside it |
| The stills (`camera_model.py`, `viewpoints.py`) and the video test (`video_motion.py`) | nothing is written into them | `--check` compares the lens and reports which rungs lie outside the viewpoint grid; the generators are not changed (a changed generator is a new data version) |

`DRONE_CAM=stock` in the environment gives the truth tools PX4's own camera again, for scoring logs flown before the
sync; with `run_sim.sh --camera stock` and `camera_fx=539.94 camera_pitch_deg=0` the old setup can be flown.

### The camera
```
66.3 x 52.2 degrees, 1280 x 960 px, fx = fy = 979.89 px, tilted 25 degrees down
sees from -1.1 to +51.1 degrees below the horizon with the drone level
(PX4's mono_cam: 99.7 degrees, fx 539.94: a person is 1.81 times larger in the profile camera)
follow rungs (camera taken at the flight height; a drone model adds its own camera offset):
rung | behind m | up m | head / feet below horizon | person px tall | feet in picture, level | with 10 deg nose up
r9 (baseline) | 9 | 5 | 20.0 / 29.1 | 155 | yes | yes
r6 | 6 | 4 | 20.8 / 33.7 | 222 | yes | yes
r4 | 4 | 3 | 17.7 / 36.9 | 331 | yes | yes
r3 | 3 | 2.5 | 14.6 / 39.8 | 439 | yes | yes
r25 (goal) | 2.5 | 2 | 6.4 / 38.7 | 568 | yes | yes
r2 | 2 | 2 | 8.0 / 45.0 | 657 | yes | no
```
- The lens is the camera's published figure, not a measurement; the tilt is a choice, not a mount. Close behind at
  2 m up a level lens would show the person from the head to about the waist; a tilt of 25 degrees shows head and feet
  and keeps the horizon at the top edge. At 2.5 m behind the feet stay in the picture when braking tips the nose up;
  at 2 m behind they do not.
- How it was checked in Gazebo: round R002 (`wiki/projects/drone/rounds/`).

### The node: range with a tilted lens
`height_range_m` (the range from the box's height, which checks the range from the feet row) assumed a level lens. With
25 degrees of tilt it read 2.6 m for a true 2.0 m at the goal rung, further apart from the feet-row range than the
check allows, so near views would have had no range at all. It now works from the rows of the head and the feet with
the lens's tilt and the drone's pitch: `H = d (tan(feet) - tan(head))`, the same number as before for a level lens
(`node/src/control/target_geometry.cpp`; unit test `ranges_with_a_tilted_lens`; 72 tests, 691 checks pass, build
`~/build/shirt_node_chain`). Not yet changed for the tilt: the yaw loop's bearing and the tracker's shift for the
camera's own turn (about 10% at 25 degrees, worked out, not measured; problem L8).

### Not brought into step
- The stills' viewpoint grid starts 4 m from the camera, so the close distances are in no still (problem C13). The range of camera heights stays as it is (the owner, 2026-12-09).
- Video test set 1 was rendered with 9 m and 6 m as its default camera place; the profile records that. Set 2 states
  each clip's place from the profile (problem C6).
- Fixed cameras of other tools still use PX4's lens: the scene copies' view cameras (`make_world.py`, 640 x 480),
  `tools/figure_check.py`, `tools/copy_stills.py`, `tools/tree_fps.py`. They are not the drone's camera in a flight.
- Every result before round R002 (the phases, the baseline R001) was flown with PX4's camera and the old heights.

### Flying the follow at a distance of the profile
```bash
BUILD=~/build/shirt_node_chain bash tools/chain_gates.sh ~/node_logs/chain_<name>          # the instruments first
BUILD=~/build/shirt_node_chain bash tools/chain_gazebo_leg.sh ~/node_logs/chain_<name> lad_r25_near   # one distance a set
bash tools/chain_gazebo_score.sh ~/node_logs/chain_<name> tools/audit/results/<date>/<name>   # marks from the profile
python3 -I tools/audit/ladder_report.py ~/node_logs/chain_<name>/manifest.tsv                # run by run, and how each ended
```
A set name is `lad_<distance>` (the profile's `follow.rungs`: `r9`, `r6`, `r4`, `r3`, `r25`, `r2`), with `_near` for the
profile's near limits and `_pi` for the Pi's speed. Marks: the true distance inside the distance's band 90% of the
time from the moment the drone first has the person inside it, never under its floor, the person within 0.4 of the
picture's centre, the run lasting its 100 s (`tools/score_follow.py`). Results are in the round pages
(`wiki/projects/drone/rounds/`), not here.
