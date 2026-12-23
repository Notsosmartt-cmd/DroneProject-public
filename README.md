# Shirt-following drone

A 250 mm quadcopter that finds one person by the shirt they wear and follows them on foot. Everything it needs runs on the aircraft: a person detector on the camera's own chip, a shirt check and a C++ control program on a Raspberry Pi 4, and PX4 on the flight controller. The pilot presses one switch to start, and keeps the radio in hand the whole time.

[![The drone turning with the wearer on a tennis court, seen from the ground and from the drone](docs/video/follow-demo.gif)](docs/video/follow-demo.mp4)

*Top: from the ground. Bottom: what the drone sees, with its own boxes and readings. The green box is the wearer. [Watch the 44-second video](docs/video/follow-demo.mp4), which goes on to a park with other people nearby. Their faces are blurred and the sound is left out.*

## Where it stands

It takes off by itself, finds the wearer, follows them, and lands when the pilot flips a switch. It does not yet keep the distance it is asked to keep.

| Date | Flight | Result |
|---|---|---|
| 2026-12-19 | First automatic take-off | Hovered 40 s and landed by itself ([finding 272](wiki/projects/drone/findings/finding-272-the-first-automatic-take-off-hover.md)) |
| 2026-12-20 | First follow, 2.5 m asked | 94 s and 86 m flown. The wearer was held 97% of the time, at 4.4 m in the middle instead of 2.5 ([finding 276](wiki/projects/drone/findings/finding-276-the-first-real-follow-94-seconds.md)) |
| 2026-12-21 | Two follows, 4 m asked | 122 s and 83 s. Held 76% and 68% of the time, at 5.3 m and 6.5 m ([finding 289](wiki/projects/drone/findings/finding-289-at-4-m-the-drone-held.md)) |

The losses in the last two flights came from a second person nearby, a low sun behind the wearer, and the wearer walking back towards the drone. All six real follows, measured the same way, are in [finding 290](wiki/projects/drone/findings/finding-290-what-the-six-real-follows-measure.md).

Known limits:
- It trails a brisk walk.
- Its shirt check often says "not the shirt" when it sees the plain back.
- Each extra person in view slows the picture rate, from 14 pictures a second with one person to about 11 with two.

## How it works

```
AI Camera (IMX500)      Raspberry Pi 4, C++ node                               Pixhawk 6C Mini
YOLO11n on the chip --> tracker --> shirt classifier --> lock --> follow  -->  PX4, Offboard mode
person boxes            one track    target / not target   who     yaw, forward
                        a person     / can't tell          it is   and climb speed
```

- **Lock, then remember.** Each track gathers evidence from the shirt classifier. The drone locks on when the score is clearly high and keeps following through views where the shirt cannot be read.
- **Follow.** The person's place on the ground comes from the box and the drone's own pose. The node sends speeds, capped in the settings, over MAVLink.
- **Safety.** If the wearer is lost it stops, then looks round for them. If the node stops, PX4's own failsafe takes over (tested in simulation). A landing switch and a motor kill switch are on the radio.
- **Trained on rendered pictures.** The shirt classifier learns from Blender scenes with labels made by the renderer. Real footage is used to check it.
- **Flown in simulation first.** PX4 runs in Gazebo with the same node and the same models as the aircraft, and with the real Pi in the loop.

![The simulated wearer and a second person in Gazebo](docs/sim-reference/gazebo-shirt-person-closeups.jpg)

## Hardware

![The drone from above: Pixhawk, Raspberry Pi 4 and camera on a Lumenier QAV250 frame](docs/img/drone-from-above.jpg)

| Part | Used here |
|---|---|
| Frame, motors, ESCs | Lumenier QAV250 (used), 5-inch propellers |
| Flight controller | Holybro Pixhawk 6C Mini, PX4 v1.18.0 |
| Companion computer | Raspberry Pi 4 (4 GB), Pi OS Lite 64-bit |
| Camera | Raspberry Pi AI Camera (Sony IMX500) |
| GPS | Holybro M9N |
| Power | Two Holybro PM02 V3 modules, 3S 1800 mAh LiPo |
| Radio | RadioMaster Pocket and R86C V2 receiver |

## Build and test the node

The control logic and its tests need only CMake and a C++17 compiler:

```bash
cmake -S node -B build
cmake --build build --target node_tests route_tests
ctest --test-dir build --output-on-failure
```

The full node also uses MAVSDK, OpenCV and NCNN, and libcamera on the Pi. CMake uses what it finds and says what it leaves out. On the Pi, `tools/pi_bench/install_node_deps.sh` installs them.

## Run it in simulation

The simulator needs PX4 v1.18.0 and Gazebo Harmonic. It has been run only in Ubuntu 24.04 under WSL 2 on Windows 11.

```bash
bash sim/gazebo/run_sim.sh        # Gazebo, the project world and PX4
bash sim/gazebo/stop_sim.sh
```

[docs/SIM_SETUP.md](docs/SIM_SETUP.md) has every command that has worked, with what it showed. Before the first run:

1. Install the Python packages: `pip install -r requirements.txt`.
2. Set `DRONE_REPO` to the folder of this repo, as WSL sees it. Shell scripts fall back to `/mnt/g/DroneProject`, the path on the PC they were written on.
3. Put the three model paths in `node/config/sim.conf` right. The model files are not in the repo.

## What is in the repo

| Folder | Contents |
|---|---|
| `node/` | The C++ node: vision, lock, follow controller, safety state machine, log, unit tests |
| `sim/gazebo/` | The PX4 and Gazebo simulation: worlds, figures, the QAV250 model, patches |
| `sim/shirt_render/` | Blender scripts for the training pictures, and the training and scoring scripts |
| `tools/one_button/` | The automatic take-off: its settings package, simulated test cases and judging |
| `tools/fast_sim/` | A picture-free simulator that runs the node's own follow code, thousands of flights an hour |
| `tools/audit/` | Scripts behind the measured findings, with their saved outputs in `results/` |
| `data/` | Reviews of the real flights: scripts, figures and saved flight-controller settings |
| `docs/` | The [roadmap](docs/STAGED_PLAN.md), the [simulation guide](docs/SIM_SETUP.md) and the [data rules](docs/DATA_POOLS.md) |
| `wiki/` | The working notes, one small page for each problem, round of work and measured finding. Start at the [overview](wiki/projects/drone/drone-project-overview.md) |

The notes were written while the work went on. They keep the wrong turns beside the corrections, and call the person who owns the drone "the owner".

**Not in the repo:** flight logs and the original videos, the photos of the shirt, the rendered training sets, model weights and downloaded scenes. Some notes mention these files, or pages that were left out. Many scripts under `data/` need the private logs and hold the paths of the PC they ran on; they are kept as a record of how each figure was made.

## Safety

This is an experiment. If you build on it, test with the propellers off first, keep a hand on the kill switch, and follow the rules for drones where you live.

## Licence

The code and documents are under the [GNU AGPL v3.0](LICENSE). The figure models in `sim/gazebo/models/actor_*` use motion data that may not be used commercially, and have their own terms. See [CREDITS.md](CREDITS.md).
