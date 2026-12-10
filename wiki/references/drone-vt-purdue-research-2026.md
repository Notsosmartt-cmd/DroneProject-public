---
title: >-
  Virginia Tech and Purdue drone research, late 2026: what is new, what is GPS-free, which sensors are named, what is missing
category: references
tags: [drone, virginia-tech, purdue, gps-denied, detection, research, overview]
sources:
  - conversation:2026-12-09
  - https://news.vt.edu/articles/2026/08/nation-s-drone-defenses-bolstered-by-new-center.html
  - https://www.purdue.edu/newsroom/2026/Q4/purdue-drone-research-advances-frontiers-of-autonomous-aviation
  - https://dronexl.co/2026/10/26/purdue-forest-drone-from-scratch-hong-kong-open-source/
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  Entry page for the Virginia Tech and Purdue drone research notes: a dated list of what is new, the honest answer on GPS-free drone detection (neither university has published one), every sensor and device the sources name, and what to watch for next.
provenance:
  extracted: 0.65
  inferred: 0.3
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Virginia Tech and Purdue drone research, late 2026

> Researched 2026-12-09 and 2026-12-10 with web search (US results only) and helper agents that read each page. Everything is a university's, a company's or a news outlet's own account; nothing was tested here, and no paper behind the main Purdue demo exists yet. Hub: [[projects/drone/drone-project-overview]]. Background only: this build follows one person in a blue shirt and uses one camera.

## The short answers

1. **GPS-free drone detection.** Neither university has published a system for it. Finding another drone never needed GPS (radio, radar, camera and sound all work without it; see [[references/drone-gps-free-sensing-explained]]). The closest items:
   - Virginia Tech's student camera-and-microphone detector for the Secret Service: the detection does not use GPS, but each node carries a GPS receiver for its own position ([[references/drone-vt-navigation-and-detection-projects]]).
   - Virginia Tech's Counter-UAS Testing and Research Center, opened 2026-08-28: it scores other people's detectors, names one radar and no results ([[references/drone-vt-counter-uas-center]]).
   - Purdue's TSUNOMI (Navy-funded, with Saab): identifies threats from fused sensor data, no sensors named ([[references/drone-purdue-facilities-and-tsunomi]]).
2. **GPS-free drone flight** (the other reading of the question) has more:
   - Purdue's forest video, October 2026: a drone follows a person through trees with no GPS, map or cloud link. Unpublished, and an open question over which parts are Purdue's ([[references/drone-purdue-forest-tracking-demo]]).
   - Purdue's five-year, $1.5M Army agreement on GPS-independent air-ground navigation (announced 2025-11-26), and its indoor motion-capture hangar.
   - Virginia Tech: magnetic-field navigation flown on an aircraft (2025), and a camera-plus-satellite-map fallback with 4.5 to 5.5 m error in simulation (2026-04).
3. **Sensors and devices actually named**, with how each works: [[references/drone-gps-free-sensing-explained]]. Table below.

## What is new, by date

| Date | Who | What | Page |
|---|---|---|---|
| 2025-09-15 | Virginia Tech | AstraNav magnetic navigation flight-tested with the National Security Institute | [[references/drone-vt-navigation-and-detection-projects]] |
| 2025-11-26 | Purdue | IDEAS Lab: $1.5M, five-year Army agreement on GPS-independent navigation | [[references/drone-purdue-forest-tracking-demo]] |
| 2026-01 | Purdue | Midwest UAS Test Site of Indiana announced (ribbon cut 2026-10-29) | [[references/drone-purdue-facilities-and-tsunomi]] |
| 2026-04-28 | Virginia Tech | Paper: camera and satellite-map navigation for GNSS loss (simulation) | [[references/drone-vt-navigation-and-detection-projects]] |
| 2026-04-30 | Virginia Tech | Student camera-and-microphone drone detector for the Secret Service | [[references/drone-vt-navigation-and-detection-projects]] |
| 2026-08-28 | Virginia Tech | Counter-UAS Testing and Research Center opens, $5M Army award | [[references/drone-vt-counter-uas-center]] |
| 2026-10-19 | Virginia Tech | Miageru: $5.6M to use mobile networks as aircraft sensors | [[references/drone-vt-navigation-and-detection-projects]] |
| late 2026-10 | Purdue | Forest-tracking video; 2026-11-02 a lab student says the system does not use the HKU planner directly | [[references/drone-purdue-forest-tracking-demo]] |
| 2026-11-17 | Purdue | Newsroom: drone research, Indiana Drone Corridor | [[references/drone-purdue-facilities-and-tsunomi]] |

## Devices named in the sources

| Device | Where | Role |
|---|---|---|
| Lidar (Livox MID360), Intel NUC, PX4 flight controller | HKU's SUPER hardware list, not Purdue's | the open-source drone the forest video's software names come from |
| Lidar-inertial odometry (FAST-LIO), planner (SUPER), mapper (ROG-Map) | forest-video overlays and comments | own position and a map without GPS |
| Motion-capture cameras | Purdue PURT hangar | indoor position reference |
| GNSS emulation and vision-based drone monitor | Purdue PURT, "under development" | drone cyber-security research |
| Magnetic sensors and M-GPS software | AstraNav with Virginia Tech | position from the Earth's magnetic field |
| Camera, neural networks, satellite maps, PX4 filter | Virginia Tech Uncrewed Systems Lab | GNSS fallback |
| 16-microphone array, Basler ace camera on a gimbal, GPS receiver, magnetometer | Virginia Tech student detector | find and triangulate a drone |
| Echodyne radar | Virginia Tech centre (display unit) | counter-drone range |
| Mobile-network radio as a sensor | Miageru | find aircraft in low airspace |

## What is missing

- No sensor models, accuracy figures or detection results from either counter-drone programme.
- No Purdue paper for the forest video; the student's email says details will be in a manuscript.
- No flight results for the Virginia Tech camera-and-satellite-map paper (hardware platform presented for later tests).
- No 2025 to 2026 page tying Virginia Tech's Hume Center to drone detection.

## What applies to this build

Nothing here is a design input yet. The forest video is the same problem as the hide-and-seek flight among trees in `docs/STAGED_PLAN.md`, but the route it describes uses a lidar, and this build adds no sensors. Two things to look for: the Purdue manuscript (does it need the lidar, or does camera-inertial odometry carry it?) and flight results for the Virginia Tech camera-and-satellite-map method. Follow goal: [[projects/drone/plan/follow-goal]].

## History

- 2026-12-10: page made; the five pages it links were written in the same research session.
