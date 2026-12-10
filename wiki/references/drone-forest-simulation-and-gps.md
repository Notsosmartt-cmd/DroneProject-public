---
title: >-
  Forest simulation: moving Blender assets into Gazebo, and GPS under bare trees
category: references
tags: [drone, simulation, gazebo, blender, gps, forest, hide-and-seek]
sources:
  - conversation:2026-12-08
  - https://gazebosim.org/api/common/7/MeshManager_8hh.html
  - https://discourse.openrobotics.org/t/a-new-blender-extention-for-making-gazebo-static-models/52807
  - https://docs.px4.io/v1.18/en/debug/failure_injection
  - https://docs.px4.io/main/en/ros/external_position_estimation.html
  - https://academic.oup.com/forestry/article/90/2/187/2605849
  - https://www.mdpi.com/2673-7418/6/2/34
  - https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10056071/
  - https://pmc.ncbi.nlm.nih.gov/articles/PMC11479190/
  - "local: PX4 v1.18.0 source in WSL (gz_bridge, Tools/simulation/gz)"
created: 2026-12-08T00:00:00Z
updated: 2026-12-08T00:00:00Z
summary: >-
  What was found on 2026-12-08 for the hide-and-seek simulations: single Blender objects can go into Gazebo as OBJ meshes but whole scenes cannot, so both tools build the same forest from one site file; published GPS error under leafless trees is a few metres for phone-class receivers; PX4's simulated GPS error is fixed in the source and needs a local change to copy that.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-08
---

# Forest simulation: moving Blender assets into Gazebo, and GPS under bare trees

> Source: web searches and a read of the installed PX4 v1.18.0 source on 2026-12-08, for the hide-and-seek checkpoints in `docs/STAGED_PLAN.md`. Nothing here was tested on this PC that day. The plan built on it is phases 10 to 16 of `docs/SIM_PLAN.md`. Hub: [[projects/drone/drone-project-overview]].

## Can a Blender world go into Gazebo?

**Single objects yes, whole scenes no.**

- **Formats.** Gazebo's mesh library lists STL, COLLADA, OBJ, glTF/GLB and FBX in its version 7 documentation; Gazebo Harmonic (installed here, Gazebo Sim 8.15.0) ships version 5, so the list for this install is not confirmed. A community add-on author reports that Blender 5 no longer exports COLLADA and that an OBJ export with PBR textures loaded in Gazebo Harmonic; another user reports a GLB model showing one side only. OBJ is the first format to try, glTF the second. Blender 4.2, also installed, still exports COLLADA, which Gazebo's animated figures need ([[references/drone-simulation-and-pi-setup]]).
- **What does not carry over.** Grass and leaves that Blender generates at render time (the Grassland scene hands the renderer 6.1 million grass objects), node-built materials, the sky and lights, weather, and camera effects. Each object's colour has to be baked into image textures first, and generated instances have to be turned into real geometry and thinned.
- **Collisions.** Gazebo should collide against plain cylinders and boxes, not the detailed mesh ([[references/drone-gazebo-vehicle-models]] gives the same advice for the drone).
- **Scene licences.** Six of the seven downloaded scenes are "royalty free" BlendKit downloads and one is CC0; exported pieces stay on this PC like the scenes themselves.

**Decision proposed in the plan:** do not port scenes. Keep one site file (launch point, the two boundary polygons, the surveyed trees) and have `make_world.py` and a Blender builder each make the same forest from it. Export only a few tree shapes from Blender for Gazebo's looks. A Gazebo flight can then be rendered again in Blender from its logged positions, which gives realistic video of a closed-loop flight.

## What the installed PX4 already has for this

Read in `~/PX4-Autopilot` (v1.18.0), not yet run:

- Worlds `forest.sdf` (pine trees from Gazebo Fuel) and `windy.sdf`.
- Drone models `x500_depth` (depth camera 640 x 480, range 0.2-19.1 m) and `x500_vision`.
- Fault commands for the simulated GPS: `failure gps off`, `stuck`, `wrong`, once `SYS_FAILURE_EN` is set. `SIM_GPS_USED` sets the reported satellite count.
- The simulated GPS error is fixed in `gz_bridge`: a slowly wandering offset with a 0.8 m amplitude constant, and reported accuracy of 0.9 m horizontal and 1.78 m vertical. No parameter changes it, so copying poor GPS under trees needs a small local change to the bridge.

## How much worse is GPS in a leafless winter forest?

No study was found for this receiver (Holybro M9N, u-blox NEO-M9N, four satellite systems at once, no correction service) under trees in both seasons. The nearest published figures:

| Study | Receiver | Open | Under trees, leaves on | Under trees, leaves off |
|---|---|---|---|---|
| Smartphone positioning in forests (journal Forestry, vol. 90) | Phones and a mapping receiver, no corrections | RMSE 1.90-2.36 m | RMSE 4.96-11.45 m | RMSE 4.51-6.72 m |
| Low-cost receivers under canopy, seasonal changes (MDPI, vol. 6) | u-blox ZED-F9P with corrections (RTK) | | about 0.17-0.18 m | about 0.07 m |
| Low-cost receivers with RTKLIB (2023) | ZED-F9P with corrections; Pixel 5 phone | phone under 0.5 m | phone about 1.5 m | no clear seasonal difference for the F9P |
| Survey receivers in mixed forest (2024) | Survey grade with corrections | | all points RMSE 2.03 m | the deciduous plot did better, measured with leaves off |

What follows for this project (inference, not measurement):

- Bare branches help, but they do not bring open-sky accuracy. In the one uncorrected comparison the leafless error was still two to three times the open-sky error. Trunks and branches block and reflect signals with or without leaves.
- Pines and other evergreens keep their needles, so a stand with many of them gains little in winter. The tree kinds in the owner's forest area are not recorded yet.
- A drone-mounted antenna with four satellite systems should do better than the phones in the first study, by an unknown amount. A working guess for planning is a few metres of slow wander with occasional jumps, against roughly 1-2 m in the open.
- That is enough to keep the drone in an area about 50 m across and to return home, and not enough to steer between trunks or to trust a narrow neck of the boundary. Trunk avoidance has to come from the camera; GPS only says roughly where the drone is.
- PX4 judges GPS by its own reported accuracy and satellite count before it allows Position or Offboard flight, so the real test is the carried walk in checkpoint 4: log what the receiver reports along the routes, in the season of the flights.

## Getting the simulation close to the real site

Inputs that replace defaults, in the order they become available:

1. The boundary polygons (in hand, kept local).
2. A tape survey of the trees: position, trunk width, lowest branch, kind; a clear path.
3. The sun's direction for the season and hour. Bark and forest-floor textures come from Poly Haven and the downloaded tree scenes: no step waits on photos or filmed footage (the owner's direction, 2026-12-08).
4. Public elevation and tree-height data from airborne laser surveys may cover the area. Fetching it means giving the site's location to a download service, so that is the owner's call.
5. The weighed aircraft and its hover throttle; the camera's calibration.
6. The logged GPS error from the carried walk, replayed in the simulator.

## Related
- [[references/drone-simulation-and-pi-setup]]
- [[references/drone-gazebo-vehicle-models]]
- [[references/drone-synthetic-shirt-data]]
- [[references/drone-video-test-standard]]

## Measured in the simulator (2026-12-09)
- PX4's stock simulated GPS was measured at 0.025 m rms horizontal error against Gazebo's true position while reporting eph 0.9 m: the "0.8 m amplitude" in its source comment does not describe what it does.
- A local patch (`sim/gazebo/px4_patches/gps_error_switch.patch`, parameter `SIM_GPS_ZONE`) gives zone presets taken from the Forestry vol. 90 figures above. Flown: open 1.74 m rms, forest edge 2.0 m, under trees 5.45 m rms (worst 10.5 m), switchable in flight or by position from a polygon file. Details and the full table: `docs/SIM_SETUP.md`, phase 10 step 6.
