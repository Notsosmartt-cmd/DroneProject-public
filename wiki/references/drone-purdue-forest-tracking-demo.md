---
title: >-
  Purdue IDEAS Lab forest-tracking drone video (October 2026): what is claimed, what the overlays show, and the Army GPS-independent navigation grant
category: references
tags: [drone, purdue, gps-denied, forest, person-following, lidar, fast-lio, super, research]
sources:
  - conversation:2026-12-09
  - https://dronexl.co/2026/10/26/purdue-forest-drone-from-scratch-hong-kong-open-source/
  - https://theprint.in/theprint-essential/an-ai-drone-can-track-people-through-forests-without-gps-how-does-it-work/3086017/
  - https://gadgetreview.com/purdue-drone-chases-people-through-a-forest-without-gps
  - https://explainx.ai/blog/purdue-ideas-lab-forest-drone-tracks-runners-no-gps-from-scratch-hku-super-claimed-vs-verified-2026
  - https://www.linkedin.com/posts/abera_purdue-embodiedai-edgeai-ugcPost-7519549199974219777-9AgH/
  - https://www.cs.purdue.edu/news/articles/2025/ideas-lab-awarded-5-year-defense-grant-to-advance-ai-controlled-airground-robotic-collaboration.html
  - https://www.cs.purdue.edu/news/articles/2024/purdues-ideas-lab-secures-funding-for-smarter-robotic-dogs.html
  - https://github.com/hku-mars/SUPER
  - https://github.com/hku-mars/SUPER-Hardware
created: 2026-12-09T00:00:00Z
updated: 2026-12-09T00:00:00Z
summary: >-
  A 44-second video from Purdue's IDEAS Lab shows a drone following a person through trees with no GPS, map or cloud link. No paper or hardware list exists yet; the video's overlays carry names of two open-source HKU packages (SUPER, FAST-LIO) and a lab student told one outlet the system does not use SUPER directly. Purdue also holds a $1.5M Army agreement on GPS-free air-ground navigation.
provenance:
  extracted: 0.65
  inferred: 0.2
  ambiguous: 0.15
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-09
---

# Purdue IDEAS Lab forest-tracking drone video

> Researched 2026-12-09. Four news pages, the lab's grant pages and the HKU repositories were read in full by helper agents; the LinkedIn post was read for its text and only part of its comments. **Everything about this drone comes from one 44-second video, a LinkedIn post and press reports. No paper, project page or hardware list exists yet.** Overview: [[references/drone-vt-purdue-research-2026]]. The sensors and software named here are explained in [[references/drone-gps-free-sensing-explained]]. This build's own forest plan: [[references/drone-forest-simulation-and-gps]].

## What was shown

- Aniket Bera (Purdue computer science, director of the IDEAS Lab) posted a 44-second video on LinkedIn in late October 2026 (DroneXL's account puts the post on about 2026-10-23; the page itself shows only "1mo").
- The drone flies between trees behind a person who is briefly hidden by a trunk, then picks them up again. The post claims **no GPS, no preloaded map and no cloud link**, with the autonomy stack running on an onboard chip, and says the team built "every layer" from scratch, including the 3D-printed carbon-fibre airframe.
- The post says the new planning and perception methods are under review and a preprint will follow. As of 2026-11-02 DroneXL found no paper on the lab's publications page or on arXiv, and this session found none either.

## What the sources say is on the drone

| Item | Source and what it says | Status |
|---|---|---|
| Lidar | ThePrint (generic: builds a 3D map from laser return times); a lab student's emailed account to DroneXL (RGB-D camera data fused with lidar point clouds) | no model named by Purdue |
| IMU | ThePrint (generic) | no model named |
| Camera | ThePrint (feeds person detection); the student: an RGB-D camera | no model named |
| Onboard computer | the post: runs "on the chip" | no model named |
| Odometry | the post lists **visual**-inertial odometry; the student and the overlay label point to **lidar**-inertial odometry (FAST-LIO) | the sources disagree |
| Mapping | the post and a student's comment: local occupancy mapping (ROG-Map is the name used in the comments) | named in comments, not confirmed by the lab |
| Planner | overlay text reads "SUPER" | see next section |
| Flight stack | DroneXL reads PX4 flight-mode bands (Stabilized, Position, Offboard) off the video | the outlet's reading |

Figures DroneXL read off the video charts, **not published by the lab**: speed peaking near 3 m/s, about 2 m above ground, trailing the person by about 5 to 10 m, and a clip joined from at least two flights.

## The attribution dispute

- The overlays carry the labels "SUPER" (a motion planner) and "FAST-LIO" (a lidar-inertial odometry package). Both come from the Mechanical Engineering lab at the University of Hong Kong (MaRS Lab, Fu Zhang): SUPER in *Science Robotics*, 2025-01-29, and FAST-LIO as open-source code. ROG-Map, the occupancy mapper named in the comments, ships inside the SUPER repository.
- HKU also published the SUPER hardware: a Livox MID360 lidar, an Intel NUC 12 computer and a PX4-compatible flight controller (NxtPx4) among other parts. Gadget Review and explainx point out that this matches the parts one would expect; **nothing shows Purdue used that list.**
- DroneXL's headline originally said the drone flies on HKU's planner and was changed on 2026-11-02 after a lab student (Kevin Biju Mathew) emailed that the system does not use SUPER directly, that the "SUPER" label is a logging artifact (an internal namespace name from early development and baseline comparisons), and that details will come in a manuscript. His email did not address the FAST-LIO label.
- ThePrint (October 30) and Gadget Review (October 28) were written before that correction. Gadget Review also calls FAST-LIO an altitude estimator; it is an odometry package, and the video's altitude chart is labelled with its name.
- Open: whether FAST-LIO or ROG-Map is used, adapted or only compared against. Wait for the manuscript.

## How it is said to follow the person

The sources describe this only in general terms: odometry gives position without satellites; an occupancy map of trunks and branches gives free space to route through; vision detects the person; when the person goes behind a tree an occlusion predictor estimates where they will reappear and tracking resumes. No source names the person detector, the tracker or any model.

## Claimed versus shown versus missing

- **Shown:** one clip of a drone weaving through trees behind a walker or runner who is briefly hidden.
- **Claimed, not independently checked:** no GPS, no prior map, no cloud link, everything onboard, occlusion prediction.
- **Missing:** a paper, tracking or prediction accuracy, endurance, failure cases or unedited runs, any replication, a hardware list, and any link between this flight and the Army grant.

## The Army agreement (separate from the video)

Purdue CS announced on 2025-11-26 a **five-year, $1.5 million cooperative agreement** between the IDEAS Lab (principal investigator Aniket Bera) and the Army's DEVCOM Army Research Laboratory: "Advanced Air-Ground Teaming for Autonomous Terrain Mapping and Threat-Aware Navigation". Drones act as scouts that give global awareness and ground robots as navigators over rough terrain, with a shared AI framework fusing perception, communication and decisions, at the Hicks Robotics and Autonomy Testbed. The page says the robots should work in hostile terrain "without the aid of GPS systems" but names no technique and no sensor, and does not mention the forest video. An earlier three-year Army project from the same lab (announced 2024) names no sensors and does not mention GPS.

## What applies here

- The forest video is the same problem as this build's hide-and-seek checkpoint, flight among trees, and the same finding as [[references/drone-forest-simulation-and-gps]]: steering between trunks has to come from onboard sensing, not GPS.
- The route the sources describe needs a **lidar**, which this build does not have, and the lab's own post lists camera-based odometry too. Nothing here can be copied until the manuscript appears, so it is a thing to watch, not a design input.
- The follow distance read off the video (5 to 10 m) is far from this build's one close distance ([[projects/drone/plan/follow-goal]]).

## Not read

TechSpot (blocked, 403) and kurs.com.ua (blocked); NewsBytes, Doonited, ukrmedia, dev.ua and i-hls (search listings only); the lab's X and YouTube posts and a lab project page (not found). The student's LinkedIn comments are known only through DroneXL.

## History

- 2026-12-09: page made from the research session that produced [[references/drone-vt-purdue-research-2026]].
