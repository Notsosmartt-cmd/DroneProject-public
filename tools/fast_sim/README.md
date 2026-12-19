# The fast simulator

Flies the drone's own follow program on a clock of its own, without pictures: about 4,500 flights an hour on the Pi 4, against 49 in Gazebo with four at once (2026-12-19). Wiki: problem S36; the research behind it: `references/drone-faster-simulation-testing-research`.

**Use it first, Gazebo second.** Compare ideas here on hundreds of flights, then fly only the best one in Gazebo, with at least one set of cases never flown before.

```bash
bash tools/fast_sim/on_pi.sh build NAME [COMMIT]              # the working copy, or any commit; about 2 minutes
bash tools/fast_sim/on_pi.sh fly NAME --n 12 low20 walk41     # the Gazebo case files of tools/one_button/cases/, judged by the same marks
bash tools/fast_sim/on_pi.sh fly NAME --n 12 low20 --set KEY=VALUE
bash tools/fast_sim/on_pi.sh library SET ...                  # new Gazebo flights into the library of errors
```

On the PC it is some twenty times faster than on the Pi and gives the same shares (`on_pc.sh`). Beside Gazebo flights only isolated, as a background job, which takes time from nobody:

```bash
MSYS_NO_PATHCONV=1 python -I tools/heavy_guard.py run --kind background NAME -- wsl.exe -d Ubuntu-24.04 -- bash -c 'BESIDE=1 LIBRARY=torso2 bash /mnt/g/DroneProject/tools/fast_sim/on_pc.sh fly BUILD --n 20 SET ...'
```

`FAST_REAL=3 FAST_STAY=7 FAST_FLICKER=0.26` before it: the wearer's shirt answered, and refused for as long, as on the real clips, not as on Gazebo's easy figure (findings 266 and 268). Judge a change of the follow both ways.

The same seed is the same flight, to the last digit, so two versions can be compared flight by flight (`--out FILE.json`). `--trace DIR` keeps every picture of every flight.

## What is real and what is stood in for

| Part | Here |
|---|---|
| `main.cpp`, the picture pipeline, tracker, lock, follow and height control | the node's own files, not a line changed |
| The clock and the threads | `prelude.hpp`, `clock.cpp`: one thread at a time, the clock jumps to the next thing due |
| PX4 and the drone | `drone.hpp`: PX4's speed control with the drone's own gains; the lags fitted to recorded flights (`fit.cpp`): within 0.06 m/s |
| The start, and the autopilot's errors of height, place, speed and heading | those of a recorded Gazebo flight, drawn by the seed |
| The person finder, the shirt check, the shoulder finder | `world.cpp`: the true geometry (`geometry.hpp`) plus the errors of recorded flights in the same situation, in unbroken stretches (`library.cpp`) |

## What it cannot tell

- It knows only errors that were recorded. A new model, another figure, shirt, light or kind of scene needs Gazebo flights first, then `library`.
- A person has one box or none. In Gazebo the detector sometimes gives them twice, above all as a wall comes in (finding 256).
- The library holds flights with the classifiers of 2026-12-18 (3.2 run 1 with the first torso classifier). Another classifier needs a library of its own flights: `LIBRARY=torso2` before the command takes the one of the second torso classifier.
- Take-off, landing, the radio and the other failsafes are not in it, nor how fast the Pi is.

## Before it is believed after a change here

Fly sets with known Gazebo results with the version that flew them, and compare (the exam of 2026-12-19 is on the S36 page). Two faults of its own were found only that way: looks for the shoulders counted as none, and the drone carried off by errors that were only the autopilot's map.
