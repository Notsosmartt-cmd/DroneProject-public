# Shirt-following drone

A 250 mm quadcopter that finds me by my shirt and follows me on foot. It all runs on board: person detection on the camera's chip, the shirt check and follow control on a Raspberry Pi 4, and flight control on a Pixhawk.

[![The drone turning with the wearer on a tennis court, seen from the ground and from the drone](docs/video/follow-demo.gif)](docs/video/follow-demo.mp4)

*Top: from the ground. Bottom: from the drone, with me in the green box. [Longer clip, 44 s](docs/video/follow-demo.mp4). Other people's faces are blurred.*

## Flights so far

Six follows on 20 and 21 December 2026, 7 min 12 s in total.

| # | Follow | Locked on me | Distance asked | Distance kept (median) | What happened |
|---|---|---|---|---|---|
| 1 | 94 s | 97% | 2.5 m | 4.4 m | [First follow, 86 m flown](wiki/projects/drone/findings/finding-276-the-first-real-follow-94-seconds.md) |
| 2 | 33 s | 81% | 2.5 m | 4.1 m | [Lost me at a pole, gave up after 6 s](wiki/projects/drone/findings/finding-280-the-second-real-follow-a-feeder.md) |
| 3 | 19 s | 93% | 2.5 m | 5.8 m | [First flight with the camera angle corrected](wiki/projects/drone/findings/finding-283-the-first-real-follow-with-the.md) |
| 4 | 81 s | 46% | 2.5 m | 5.1 m | [I kept dropping out of the bottom of the picture. I landed it by hand](wiki/projects/drone/findings/finding-286-after-the-angle-fix-the-drone.md) |
| 5 | 122 s | 76% | 4 m | 5.3 m | [Second person walking next to me](wiki/projects/drone/findings/finding-289-at-4-m-the-drone-held.md) |
| 6 | 83 s | 68% | 4 m | 6.5 m | [Low sun behind me, lost for 12.8 s](wiki/projects/drone/findings/finding-289-at-4-m-the-drone-held.md) |

Distances are measured from the video afterwards, not taken from the drone's own estimate. [Finding 290](wiki/projects/drone/findings/finding-290-what-the-six-real-follows-measure.md) compares all six.

One switch takes off, another lands. In the [first automatic hover](wiki/projects/drone/findings/finding-272-the-first-automatic-take-off-hover.md) it stayed within 0.34 m of its spot for 30 s.

## What still goes wrong

- **It hangs back.** Asked for 4 m, it kept 5.3 and 6.5 m. In Gazebo the same settings keep 4.0 m, and I don't know why yet. ([F23](wiki/projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays.md), [finding 291](wiki/projects/drone/findings/finding-291-in-gazebo-flight-1s-geometry-at.md))
- **It misses the shirt from behind.** In flights 1 and 2 it recognised 95% of front views, 88% of side views and 42% of back views. Part of that was boxes drawn too high, corrected since flight 3. ([finding 281](wiki/projects/drone/findings/finding-281-with-the-boxes-the-drone-uses.md))
- **More people slow it down.** 14 pictures a second with one person in view, 10 to 12 with two or three. Each shirt check takes about 40 ms. ([L22](wiki/projects/drone/problems/L22-the-shirt-check-costs-about-40-ms.md))
- **It can't see obstacles.** Nothing on it detects a pole or a tree.

## How it works

```
AI Camera (IMX500)      Raspberry Pi 4, C++                                    Pixhawk 6C Mini
YOLO11n on the chip --> tracker --> shirt check --> lock --> follow       -->  PX4, Offboard mode
14 pictures a second    one track   yes / no /      who      turn, forward,
                        a person    can't tell      it is    climb
```

- **Shirt check:** two small classifiers, one for the whole person and one for the upper body. They were trained on 7,497 crops from Blender renders and no real photos. Real footage is only for testing.
- **Lock:** answers add up over several pictures, so a few wrong ones don't lose me.
- **Lost:** it stops, hovers and turns to look for up to 60 s.
- **Program crash:** PX4's own failsafe takes over. Tested in simulation only.

The same program flies in Gazebo, where it has done about 2,000 simulated flights. For quick comparisons there's a [simulator without pictures](tools/fast_sim/README.md) that runs 4,500 flights an hour on the Pi. Gazebo manages 49 on a desktop PC.

![The simulated wearer and a second person in Gazebo](docs/sim-reference/gazebo-shirt-person-closeups.jpg)

## Parts

![The drone from above: Pixhawk, Raspberry Pi 4 and camera on a Lumenier QAV250 frame](docs/img/drone-from-above.jpg)

| Part | |
|---|---|
| Frame, motors, ESCs | Lumenier QAV250 (used), 5-inch propellers |
| Flight controller | Holybro Pixhawk 6C Mini, PX4 v1.18.0 |
| Computer | Raspberry Pi 4 (4 GB), Pi OS Lite 64-bit |
| Camera | Raspberry Pi AI Camera (Sony IMX500) |
| GPS | Holybro M9N |
| Power | 3S 1800 mAh LiPo, two Holybro PM02 V3 modules |
| Radio | RadioMaster Pocket, R86C V2 receiver |

## Build and test

You need CMake and a C++17 compiler:

```bash
cmake -S node -B build
cmake --build build --target node_tests route_tests
ctest --test-dir build --output-on-failure
```

```
1/2 Test #1: node_tests .......................   Passed    0.24 sec
2/2 Test #2: route_tests ......................   Passed    0.00 sec
```

That's 2,291 checks. The full program also needs MAVSDK, OpenCV, NCNN and, on the Pi, libcamera. `tools/pi_bench/install_node_deps.sh` installs them there.

## Run the simulator

You need PX4 v1.18.0 and Gazebo Harmonic. I've only run it in Ubuntu 24.04 under WSL 2 on Windows 11.

1. `pip install -r requirements.txt`
2. Set `DRONE_REPO` to this folder's path in WSL. Without it the scripts look in `/mnt/g/DroneProject`.
3. Set the three model paths in `node/config/sim.conf`. The model files aren't in the repo, so you'll need your own.

```bash
bash sim/gazebo/run_sim.sh
bash sim/gazebo/stop_sim.sh
```

[docs/SIM_SETUP.md](docs/SIM_SETUP.md) lists the commands that have worked and what each one printed.

## Folders

| Folder | Contents |
|---|---|
| `node/` | The C++ program on the Pi, and its tests |
| `sim/gazebo/` | Simulated worlds, people and the drone model |
| `sim/shirt_render/` | Blender scripts for the training pictures, training and scoring |
| `tools/one_button/` | Automatic take-off: settings, test cases, scoring |
| `tools/fast_sim/` | The simulator without pictures |
| `tools/audit/` | Scripts behind the findings, with their output |
| `data/` | Flight reviews and saved flight-controller settings |
| `docs/` | [Roadmap](docs/STAGED_PLAN.md), [simulator guide](docs/SIM_SETUP.md), [training data rules](docs/DATA_POOLS.md) |
| `wiki/` | 289 findings, 172 problems and 44 rounds of work, one page each. Start at the [overview](wiki/projects/drone/drone-project-overview.md) |

In the wiki, "the owner" is me and "the wearer" is whoever has the shirt on. Wrong turns are left in, with their corrections.

Flight logs, original videos, shirt photos, training pictures and model files are not included. Many scripts in `data/` need those logs and won't run without them.

## Licence

[GNU AGPL v3.0](LICENSE), except the figures in `sim/gazebo/models/actor_*`, which are for non-commercial use only. See [CREDITS.md](CREDITS.md).
