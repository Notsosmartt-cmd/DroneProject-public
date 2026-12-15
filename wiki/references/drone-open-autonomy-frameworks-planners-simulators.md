---
title: >-
  Open autonomy frameworks, Pi-based PX4 drones, coverage planners and simulators (checked 2026-12-10)
category: references
tags: [drone, github, open-source, px4, mavsdk, coverage-planning, simulation, patrol, research]
sources:
  - conversation:2026-12-10
  - https://github.com/CopterExpress/clover
  - https://github.com/mavlink/MAVSDK
  - https://github.com/alireza787b/mavsdk_drone_show
  - https://github.com/stephendade/Rpanion-server
  - https://github.com/mavlink/mavlink-router
  - https://github.com/ctu-mrs/mrs_uav_system
  - https://github.com/aerostack2/aerostack2
  - https://github.com/Auterion/px4-ros2-interface-lib
  - https://github.com/robin-shaun/XTDrone
  - https://github.com/KumarRobotics/kr_autonomous_flight
  - https://github.com/Fields2Cover/Fields2Cover
  - https://github.com/ethz-asl/polygon_coverage_planning
  - https://github.com/PX4/PX4-gazebo-models
  - https://github.com/unitsSpaceLab/Forest3D
  - https://github.com/iamaisim/ProjectAirSim
  - https://github.com/PegasusSimulator/PegasusSimulator
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  The most useful finds for patrol and search are already in the node's own library (MAVSDK's C++ mission, follow and geofence examples) and in QGroundControl's survey planner; Fields2Cover can generate coverage waypoints in C++. COEX Clover is the one maintained PX4 drone built on a Pi 4 with a camera. PX4's own Gazebo models ship a forest world.
provenance:
  extracted: 0.75
  inferred: 0.2
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Open autonomy frameworks, Pi-based PX4 drones, planners and simulators

> Checked 2026-12-10 by a helper agent. It read the READMEs, and stars, last push and licence come from the GitHub API that day; I spot-checked the main ones. No code was run. Capabilities are as each README states them; "(inference)" marks the rest. Drone-interception projects were left out on purpose. The earlier follow-me search is [[references/drone-open-source-follow-me-projects]]; the other two pages from this search are [[references/drone-open-person-detection-from-drones]] and [[references/drone-open-vision-navigation-and-avoidance]].

## Pi-based PX4 or ArduPilot platforms and companion tools

| Repo | What it is | Stack | Stars, last push, licence | For this build |
|---|---|---|---|---|
| **CopterExpress/clover** (COEX Clover) | a ROS framework and ready Pi image for PX4 drones; the kit uses a Pi 4 | PX4, ROS Noetic, Raspbian Buster, MAVROS, OpenCV, marker poses; Python | 697, 2026-11, MIT (docs CC BY-NC-SA) | the closest match in hardware: PX4 with a Pi 4 and a camera. Its image is old, so borrow ideas rather than run it beside MAVSDK. It also has a Pi-camera optical-flow node ([[references/drone-open-vision-navigation-and-avoidance]]) |
| alireza787b/mavsdk_drone_show | PX4 fleet tool with a search-and-rescue mode ("QuickScout") that plans coverage and flies it in PX4 Mission mode; leader-follower | PX4, MAVSDK, Gazebo | 342, 2026-12, **PolyForm Noncommercial** or commercial | search-pattern ideas in the same PX4 and MAVSDK setup; the same author as PixEagle |
| stephendade/Rpanion-server | web setup page on the companion: network, video, MAVLink routing, logs | node.js; Pi 3B+, Jetson | 197, 2026-12, GPL-3.0 | a field tool for the Pi; its README says Pi ribbon-cable cameras are not detected automatically |
| mavlink/mavlink-router | routes MAVLink between serial and network ends | C++ | 628, 2026-10, Apache-2.0 | lets the node and a ground station share the Pi's serial link to the Pixhawk |
| h2r/pidrone_pkg | a university teaching drone on a Pi: camera optical flow, a Kalman filter | ROS 1, Python | 23, 2025-12, GPL-3.0 | teaching material on camera-only state estimation |
| StarlingUAS/ProjectStarling | flight-arena setup | ROS 2, PX4, Docker | 18, 2023-03 | inactive |

## Research autonomy stacks

| Repo | What it is | Target | Stars, last push, licence | For this build |
|---|---|---|---|---|
| **mavlink/MAVSDK** | the library the node already uses; its C++ examples include `offboard`, `follow_me`, `fly_mission`, `fly_qgc_mission`, `geofence` | C++ | 973, 2026-12, BSD-3 | direct: `fly_qgc_mission` flies a plan drawn in QGroundControl |
| ctu-mrs/mrs_uav_system | a whole onboard UAV system; PX4 through its own interface | ROS 2 Jazzy, C++ | 653, 2026-12, BSD-3 | controller and estimator designs to study; too heavy for a Pi 4 (inference) |
| aerostack2/aerostack2 | ROS 2 framework with behaviours and behaviour trees | ROS 2; PX4 through a platform package | 423, 2026-12, BSD-3 | a mission-layer pattern worth copying; adopting it means ROS 2 |
| Auterion/px4-ros2-interface-lib | write custom PX4 flight modes that PX4 treats as its own | ROS 2, C++ | 189, 2026-12, BSD-3 | the ROS 2 alternative to Offboard: a "follow" mode PX4 knows by name |
| PX4/px4_ros_com | example ROS 2 nodes talking to PX4 over its DDS link | ROS 2, C++ | 232, 2025-11, BSD-3 | reference if the node ever moves to DDS |
| robin-shaun/XTDrone | simulation platform for detection and tracking, SLAM, formations; a ROS 2 successor exists (XTDrone2) | PX4, ROS 1, Gazebo | 1,753, 2026-10, MIT | ready target-tracking scenes; documents mostly in Chinese |
| KumarRobotics/kr_autonomous_flight | GPS-denied autonomy tested under forest canopy | ROS 1; lidar and VIO | 799, 2026-04 | planner ideas for trees; its sensors are outside the build |
| PX4/PX4-Avoidance | obstacle avoidance | ROS 1; depth sensors | 755, 2024-04, BSD-3, **archived** | needs depth sensors |
| uzh-rpg/agilicious | agile quadrotor hardware and software | own hardware, not PX4 | 668, 2023-03 | low |

## Mission, patrol and coverage planners

| Repo | What it is | Stack | Stars, last push, licence | For this build |
|---|---|---|---|---|
| **Fields2Cover/Fields2Cover** | coverage paths for non-convex areas with obstacles: back-and-forth, snake and spiral patterns | C++17, Python bindings | 945, 2026-12, BSD-3 | could be linked into the C++ node to turn a search polygon into waypoints (inference) |
| ethz-asl/polygon_coverage_planning | back-and-forth coverage and shortest paths in polygons with holes | ROS 1, C++ | 671, 2023-11, GPL-3.0 | strong, but ROS 1 and GPL |
| open-navigation/opennav_coverage | coverage task server built on Fields2Cover | ROS 2 | 328, 2026-12, Apache-2.0 | made for ground robots (inference) |
| ctu-mrs/EnergyAwareMCPP | energy-aware coverage for several UAVs | C++ | 64, 2024-06, GPL-3.0 | research reference |
| **mavlink/qgroundcontrol** | ground station with survey and corridor-scan planners (known features, not in the README) | Qt, C++ | 5,168, 2026-12, Apache-2.0 | the easiest route: draw the search or patrol in QGroundControl and fly it with MAVSDK |

## Simulators beyond plain PX4 Gazebo

| Repo | What it is | Stars, last push, licence | For this build |
|---|---|---|---|
| **PX4/PX4-gazebo-models** | PX4's own Gazebo models; `worlds/` includes `forest.sdf`, `baylands.sdf`, `lawn.sdf` | 117, 2026-10, BSD-3 | a forest world already in the installed PX4 setup |
| unitsSpaceLab/Forest3D | builds Gazebo forest worlds from elevation data and Blender assets, with chosen tree, rock and bush densities | 73, 2026-06, **AGPL-3.0** | generated tree courses; the project already uses Blender. Its author warns that dense scenes are slow |
| iamaisim/ProjectAirSim | the successor to AirSim: PX4 SITL and HITL, C++ and Python clients, ROS 2 bridge | 974, 2026-12, MIT | the active successor; its README says Microsoft dropped it and former engineers carry it on |
| PegasusSimulator | multi-drone simulation on NVIDIA Isaac Sim with PX4 | 932, 2026-08, BSD-3 | photoreal cameras; Isaac Sim was set aside earlier |
| learnsyslab/gym-pybullet-drones | reinforcement-learning quadcopter environments | 2,238, 2026-12, MIT | not PX4 |
| microsoft/AirSim; Colosseum; flightmare; rotors_simulator | older simulators | — | replaced, archived or idle |

## What applies here (inference)

1. **The node's own library already covers patrol and search.** MAVSDK's `fly_qgc_mission`, `geofence` and `follow_me` examples are in the node's language and library, so no new framework is needed.
2. **For generated search patterns, Fields2Cover** (BSD-3, C++) fits inside the node. QGroundControl's survey planner does the same by hand.
3. **Clover** is worth reading for how it sets up a Pi 4 with PX4 and a camera, and for its flow node.
4. **`forest.sdf` and Forest3D** give tree worlds beside the project's own Blender-built copies.
5. **Licences to watch:** mavsdk_drone_show is free only for non-commercial use; Forest3D is AGPL; polygon_coverage_planning is GPL.

## History

- 2026-12-10: page made on the owner's request for a wider search than the first follow-me one.
