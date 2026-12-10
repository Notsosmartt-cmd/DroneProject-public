---
title: >-
  Gazebo vehicle models: the stock x500 and building a QAV250 model
category: references
tags: [drone, simulation, gazebo, px4, model, qav250]
sources:
  - conversation:2026-12-03
  - https://docs.px4.io/main/en/sim_gazebo_gz/
  - https://raw.githubusercontent.com/gazebosim/gz-sim/gz-sim8/src/systems/multicopter_motor_model/MulticopterMotorModel.cc
  - https://ctu-mrs.github.io/docs/simulations/gazebo/custom_drone
  - https://ctu-mrs.github.io/docs/simulations/gazebo/simulation_motor_thrust
  - https://github.com/ethz-asl/data-driven-dynamics
  - https://discuss.px4.io/t/heavy-drone-climbs-unresponsively-after-takeoff-in-px4-sitl-gazebo/39412
  - https://discuss.px4.io/t/thrust-and-torque-constants-in-toml-geometry-description-and-sitl-gazebo-models/5986/3
  - https://www.fpv24.com/en/lumenier/lumenier-fx2206-13-2000kv-motor
created: 2026-12-03T00:00:00Z
updated: 2026-12-09T19:00:00Z
summary: >-
  Which drone the PX4 Gazebo simulation flies (the stock x500, a 2 kg 500 mm quad), how Gazebo's motor model and PX4's airframe file fit together, how others build their own vehicle models, and what a QAV250 model would need.
provenance:
  extracted: 0.75
  inferred: 0.2
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-03
---

# Gazebo vehicle models: the stock x500 and building a QAV250 model

> Researched 2026-12-03. Local facts were read from PX4 v1.18.0 in WSL (`~/PX4-Autopilot`). A QAV250 model was built from estimates and flown in the simulator on 2026-12-09 (section "Built 2026-12-09" below). Hub: [[projects/drone/drone-project-overview]]. Simulation setup: [[references/drone-simulation-and-pi-setup]].

## What the simulation flies now
- **A preset model.** `make px4_sitl gz_x500_mono_cam` (and the project's `run_sim.sh`) spawns PX4's stock `x500_mono_cam`: the `x500` quad plus a forward camera (`mono_cam`, 1280 x 960, 99.7° field of view, mounted 0.12 m forward and 0.24 m up).
- **Which real drone it is:** PX4's docs call it "Quadrotor (x500)". Its own `model.config` describes the NXP HoverGames development kit, and its frame mesh is `NXP-HGD-CF.dae`. Model files are BSD 3-Clause (Rudis Laboratories, 2022). It is not a QAV250 and PX4 ships no QAV250 model.
- **Numbers from its files** (`Tools/simulation/gz/models/x500_base/model.sdf`, `x500/model.sdf`, airframe `4001_gz_x500`):

| Property | x500 value |
|---|---|
| Body mass | 2.0 kg (each rotor link 0.016 kg) |
| Body inertia | Ixx = Iyy = 0.0217, Izz = 0.040 kg·m² |
| Rotor positions (PX4 `CA_ROTOR*_PX/PY`) | x ±0.13 m, y ±0.20 to ±0.22 m (about 500 mm across) |
| `motorConstant` | 8.54858e-06 N per (rad/s)² |
| `momentConstant` | 0.016 m |
| `maxRotVelocity` | 1000 rad/s |
| Motor time constants | 0.0125 s up, 0.025 s down |
| PX4 motor output range | `SIM_GZ_EC_MIN` 150, `SIM_GZ_EC_MAX` 1000 (rad/s) |
| PX4 hover throttle | `MPC_THR_HOVER` 0.6 |
| Max thrust (computed) | 1000² × 8.549e-6 = 8.55 N per rotor, 34.2 N total against 19.6 N weight: thrust-to-weight about 1.74 |

- The airframe file also sets `NAV_DLL_ACT` 2, which is why the simulation refuses to arm without a ground station (phase 1).
- **The other stock multicopters** are all x500 variants (depth camera, vision odometry, lidars, gimbal, optical flow, downward camera) plus `px4vision`; the rest are planes, VTOLs, rovers and a boat.

## How a Gazebo multicopter model works (checked in the source)
A PX4 Gazebo vehicle is two files that must agree:
1. **The Gazebo model (SDF):** links with mass and inertia, a revolute joint per rotor, meshes for looks, simple shapes for collisions, sensors (IMU, barometer, magnetometer, GPS, camera), and one `MulticopterMotorModel` plugin per rotor.
2. **The PX4 airframe file** (`ROMFS/px4fmu_common/init.d-posix/airframes/<id>_gz_<name>`): sets `PX4_SIM_MODEL`, the rotor geometry for control allocation (`CA_ROTOR_COUNT`, `CA_ROTOR<n>_PX/PY/KM`), the motor output range (`SIM_GZ_EC_FUNC/MIN/MAX`), and tuning defaults such as `MPC_THR_HOVER`.

From Gazebo Harmonic's `MulticopterMotorModel.cc` (gz-sim8 branch, read 2026-12-03):
- PX4 publishes each motor's command as a rotor speed in rad/s on `/<model>/command/motor_speed` (PX4's `GZMixingInterfaceESC.cpp`), scaled between `SIM_GZ_EC_MIN` and `SIM_GZ_EC_MAX`.
- The plugin caps the command at `maxRotVelocity`, filters it with the up/down time constants, and spins the joint at command ÷ `rotorVelocitySlowdownSim`. That setting only slows the visible propeller; it cancels out of the force.
- **Thrust per rotor = (rotor speed in rad/s)² × `motorConstant`.** Yaw torque = thrust × `momentConstant`. Rotor drag and a rolling moment scale with rotor speed times their own coefficients.
- So a model's top speed (`maxRotVelocity`) and PX4's `SIM_GZ_EC_MAX` should match, and `motorConstant` sets the thrust at that speed.
- Older guides (Gazebo Classic, the CTU MRS motor page) use a different scaling, where thrust comes from a 0-1 signal; their numbers don't carry over to Harmonic.

## How others build their own models
- **PX4's documented route** (PX4 docs, Gazebo Simulation, "Adding a Model"): write an airframe file with `PX4_SIMULATOR=gz`, a default world and `PX4_SIM_MODEL`; add a CMake target for it; put the model in `Tools/simulation/gz/models/` (normal mode) or `~/.simulation-gazebo/models/` (standalone mode). The docs add that any model on `GZ_SIM_RESOURCE_PATH` can be used, though `make px4_sitl gz_<model>` targets won't exist for it.
- **Start from a working model and change one thing at a time.** PX4 forum answers repeat this: copy the stock quad, confirm it flies, then change mass, geometry and motors. The target name, airframe name and model name must match.
- **CTU MRS lab (Prague):** a published tutorial builds a custom drone as a Jinja template that generates the SDF at spawn time, with macros for mass and inertia (inertia from a cylinder approximation), arm and propeller meshes, the motor plugin and sensors, and a PX4 airframe file. Their PX4 side still uses mixer files, which PX4 v1.18 replaced with the `CA_` parameters.
- **Meshes from CAD or Blender:** users convert CAD to meshes (STL, DAE) for the visuals and keep collisions as simple shapes. Static meshes can go from Blender as OBJ, glTF or STL; only animated figures need COLLADA, which Blender 5.3 lacks ([[references/drone-simulation-and-pi-setup]]).
- **Motor constants from measurement:** the plugin needs thrust at a known rotor speed. The usual source is a thrust stand with an RPM sensor (fit thrust ÷ speed², convert RPM to rad/s). A PX4 forum answer says the ratio of torque to thrust matters more than the absolute moment constant.
- **Pitfall from the forum:** a heavy custom model that would not hover at the expected throttle, where tuning `motorConstant` alone didn't fix it. The check that matters is hover throttle in simulation against the real aircraft.
- **From flight logs:** ETH Zurich's `data-driven-dynamics` fits a parametric model to PX4 `.ulg` logs and writes it into a PX4 Gazebo plugin. It targets Gazebo Classic (PX4-SITL_gazebo), so using it with Harmonic would mean porting.
- **No ready-made 250 mm racer model** for PX4 with Gazebo Harmonic turned up in the search; the nearest are user-measured values for larger frames posted on the PX4 forum.

## What a QAV250 model would need
| Item | Source | Status |
|---|---|---|
| All-up weight with the Pixhawk, Pi 4, GPS, camera and 1800 mAh pack | Weigh it | Not possible until the parts arrive |
| Motor-to-motor spacing and centre of mass | Measure the frame | Frame is here; not measured |
| Inertia | Cylinder or box approximation from size and weight (as in the MRS tutorial), later from logs | Estimate |
| Motor and prop | FX2206-13 2000KV (32 g each, per a retailer page) on 5-inch props, 3S; expected but unconfirmed on the bought frame | No published thrust test found for this motor and prop |
| `motorConstant`, `maxRotVelocity` | Thrust stand with RPM, or fitted so simulated hover throttle matches the real `MPC_THR_HOVER` from the first flights | Not measured |
| `momentConstant` | Prop data or the x500's 0.016 as a starting ratio | Estimate |
| Camera pose | Measure on the Pi mount once built | Mount not built |
| PX4 airframe values | `CA_ROTOR*` from the measured spacing, `SIM_GZ_EC_MAX` = `maxRotVelocity`, `MPC_THR_HOVER` from flight | — |

**A way to add it without editing PX4 (proposed 2026-12-03; used for the 2026-12-09 build, below):** keep the model in `sim/gazebo/models/qav250/` (already on `GZ_SIM_RESOURCE_PATH` in `run_sim.sh`), start PX4 with the x500 airframe number and `PX4_SIM_MODEL=qav250`, and pass the QAV250's `CA_ROTOR*`, `SIM_GZ_EC_MAX` and `MPC_THR_HOVER` as `PX4_PARAM_<name>` variables, the same way `sitl.params` is loaded. The alternative is PX4's documented route of a new airframe file and CMake target inside the PX4 tree.

## Built 2026-12-09 from estimates (SIM_PLAN phase 10 step 4)
The owner asked for the model with an inferred weight before the drone is weighed. Files: `sim/gazebo/models/qav250/`, `sim/gazebo/params/qav250.params`; started with `run_sim.sh --model qav250` (x500 still the default). Full table, commands and figures: `docs/SIM_SETUP.md`, "Phase 10 step 4".
- **Estimates used:** 0.73 kg all-up (archived parts estimate with the 1800 mAh pack and the AI Camera); motors 0.0884 m from the centre on both axes (250 mm diagonal); inertia Ixx 0.0015, Iyy 0.0023, Izz 0.0035 kg·m² (motors as point masses plus a box); `maxRotVelocity` = `SIM_GZ_EC_MAX` = 1860 rad/s (2000 KV x 11.1 V x 0.8); `motorConstant` 1.3007e-06 (4.5 N per rotor at full speed); `momentConstant` 0.016 kept from the x500; the x500's sensors and the same `mono_cam`, mounted 0.08 m forward and 0.01 m up.
- **How it was added:** the route proposed above, with one detail found on the way: PX4's `make px4_sitl gz_<model>` targets force `PX4_SIM_MODEL`, and `px4-rc.gzsim` spawns from `PX4_GZ_MODELS`, so `run_sim.sh` starts the PX4 binary itself from `build/px4_sitl_default/rootfs` with `PX4_SYS_AUTOSTART=4010`, `PX4_SIM_MODEL=gz_qav250` and `PX4_GZ_MODELS` set to the repo's models folder. PX4 keeps parameters in its file between runs, so every x500 start now also sets the x500's own values (`params/x500.params`).
- **Hover throttle check:** PX4 maps its 0-1 motor command onto `SIM_GZ_EC_MIN`-`SIM_GZ_EC_MAX` (150-1860 rad/s), so the expected hover is (1173 - 150) / 1710 = 0.598. Measured with PX4's hover thrust estimate: **0.598** for the QAV250 and 0.740 for the x500 (which the same sum predicts; the x500 airframe's `MPC_THR_HOVER` 0.6 is only a starting value that the estimator corrects).
- **Rate gains matter for a small frame:** with the x500's default rate gains the model rolled back and forth at 89 deg/s rms and showed a false hover throttle of 0.489 (motors swinging widely give more average thrust than their average speed suggests). With the rate gains from PX4's HolyBro QAV250 airframe (`4052_holybro_qav250`) it held position within 0.04 m and attitude within 0.12° (sd), like the x500. Estimate behind it: the 250 mm frame turns about 3.8 times faster per unit of command than the x500.
- **Phase 6 tracking** with the QAV250 in the Grass and trees copy passed 1 of 1 (the x500 passed 10 of 10 there).
- **Still estimates:** mass, thrust, inertia, rotor spacing and camera pose. Refit order once the drone is weighed and flown: mass from the scale, then `motorConstant` so the model hovers at the real logged hover throttle, then `CA_ROTOR*` and the camera mount from tape measurements.

## Recommendation (2026-12-03, before the build)
- **Keep the stock x500 for simulation phases 5-6.** The node only sends yaw-rate and forward-speed setpoints and PX4 flies the airframe, so control logic, lock rules and failsafes carry over. What doesn't carry over (flight feel, tuning, how fast it turns) is proved on the real quad anyway.
- **Build a QAV250 model once there is something real to fit it to:** the weighed aircraft, the measured frame, and the hover throttle from the first real flights. A model built from guessed constants would look like the QAV250 without behaving like it.
- An early, look-alike version (QAV250 size and camera height, x500-like constants scaled to the estimated weight) would mainly change what the camera sees: a lower, smaller aircraft. That is worth having only if camera height or field of view turns out to matter in phase 6.

## Sources
- PX4 docs, Gazebo Simulation (main branch, read 2026-12-03): vehicle list, standalone mode, "Adding New Worlds and Models".
- Gazebo Harmonic source `MulticopterMotorModel.cc` (gz-sim8): thrust and torque formulas.
- PX4 v1.18.0 source in WSL: `x500`, `x500_base`, `mono_cam` models, airframe `4001_gz_x500`, `GZMixingInterfaceESC.cpp`.
- CTU MRS docs: "Adding a custom drone to the simulation (tutorial)" and "Gazebo Motor Parameters" (Gazebo Classic scaling).
- PX4 forum threads on custom models, motor constants and a heavy custom model's hover problem (seen through search-result summaries; the threads were not read in full).
- ETH Zurich `data-driven-dynamics` README.
- FPV24 product page for the Lumenier FX2206-13 2000KV (weight 32 g).

## Related
- [[references/drone-simulation-and-pi-setup]]
- [[journal/drone-simulation-session-2026-12-03]]
- [[synthesis/drone-qav250-verified-build-2026-11]]
