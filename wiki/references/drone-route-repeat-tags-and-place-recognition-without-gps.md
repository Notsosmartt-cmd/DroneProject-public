---
title: >-
  Lighter ways to hold a route without GPS: bearing-only teach-and-repeat, printed tags as landmarks, place recognition on a Pi 4, and dead reckoning from a camera velocity
category: references
tags: [drone, gps-denied, teach-and-repeat, apriltag, place-recognition, dead-reckoning, patrol, research]
sources:
  - conversation:2026-12-10
  - https://ar5iv.arxiv.org/html/1711.05348
  - https://github.com/gestom/stroll_bearnav
  - https://github.com/broughtong/bearnav2
  - https://ar5iv.labs.arxiv.org/html/2010.11326
  - https://github.com/QVPR/teach-repeat
  - https://arxiv.org/html/2503.13090
  - https://ar5iv.arxiv.org/html/1809.05757
  - https://www.dynsyslab.org/wp-content/papercite-data/pdf/pfrunder-crv14.pdf
  - https://www.mdpi.com/2079-9292/15/8/1582
  - https://www.mdpi.com/2078-2489/13/10/501
  - https://github.com/stephendade/aprilmav
  - https://github.com/DroneBlocks/dexi_apriltag
  - https://ar5iv.labs.arxiv.org/html/2010.00716
  - https://arxiv.org/html/2611.21996
  - https://docs.px4.io/main/en/sensor/optical_flow.html
  - https://docs.px4.io/main/en/advanced_config/gnss_degraded_or_denied_flight.html
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  Teach-and-repeat with one camera corrects only heading from the picture and takes distance along the path from some odometry; it ran at 15 Hz on a Pi 3B+ on ground robots and tolerated 20% odometry error, but no forward-camera drone has done it outdoors. Printed tags are the one cheap absolute fix with outdoor range figures. No light place-recognition method is shown to work in woodland on a Pi 4.
provenance:
  extracted: 0.75
  inferred: 0.2
  ambiguous: 0.05
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Lighter ways to hold a route without GPS

> **The owner ruled out printed tags and teach-and-repeat later the same day;** this page stays as the record of what was looked at.
>
> Researched 2026-12-10 by a helper agent; pages were read through a summarising fetch tool, and "search" marks items seen only in a search summary. Nothing was run. Used by [[projects/drone/plan/gps-fence-only-design]]. Full VIO and SLAM are on [[references/drone-camera-position-vio-on-pi4-for-px4]] and [[concepts/drone-slam-camera-only-and-camera-imu-map]].

## Teach-and-repeat with one camera

The idea: drive or carry the vehicle along the route once and store pictures along it. To repeat, compare the live picture with the stored one for that stretch and **correct only the heading**; how far along the route the vehicle is comes from odometry. Sideways error shrinks by itself as long as the route has turns.

| Work | Needs | Compute | Result |
|---|---|---|---|
| Krajnik and others 2018 (stroll_bearnav) | one camera, odometry for distance; features stored every 0.2 m | Atom 330, 320 by 240 | error fell from about 1 m to 0.2 to 0.3 m on a 60 m outdoor path; 66 outdoor runs over 10 days. Code has no licence file visible |
| BearNav2 | camera, odometry | not given | MIT licence |
| **QVPR teach-repeat** (2021) | one camera, odometry | **15 Hz on a Raspberry Pi 3B+**, images as small as 115 by 44 | **tolerates 20% odometry error**; a 550 m outdoor route repeated up to four months later. BSD-2-Clause. Ground robots only |
| SSM-Nav2 (2025) | a Tello drone indoors; distance from integrated velocity commands | an external GPU PC | no code |
| Warren and others 2019 | **stereo** camera on a gimbal, Jetson TX2 | 15 Hz | 450 m loop at 12 m up, under 1.5 m cross-track error; not monocular, not Pi-class |
| AR.Drone work 2012 to 2016 | heading from the camera; distance from a downward flow sensor or dead reckoning | off board or Odroid | a later paper notes that integrating noisy velocity can give large errors (search for the originals) |

- **Every version needs distance along the path from somewhere.** On drones it came from a downward flow or height sensor, or from integrated velocity commands.
- **Not found:** a forward-camera-only drone doing teach-and-repeat outdoors; any teach-and-repeat for drones in forest from 2022 to 2026.

## Printed tags as landmarks

- **Range:** an 18 cm AprilTag was detected to 12.5 m at 960 by 540, 20.5 m at 1920 by 1080 and 34.7 m at 4K; ArUco reached 10.9 to 16 m. A 26 cm tag at 4K reached 57 m. Sunny against cloudy differed by 2%.
- **Estimate for this build:** detection needs roughly 10 to 20 pixels across the tag, so a 26 cm tag at 640 pixels wide and the camera's 66 degree view is good to roughly 6 to 12 m (the helper's estimate); the camera's 2028-wide mode would reach about three times as far.
- **Speed on a Pi 4:** no proper benchmark. One project's author says a Pi 4 manages more than 5 fps; one post reports 15 fps at 160 by 120.
- **Accuracy:** tag-based landing error 0.08 to 0.16 m against 0.27 to 1.20 m for GPS (a Pi 5 on ArduPilot). Pose error grows with distance and with viewing angle. A rolling-shutter Pi camera gives poorer pose under motion blur.
- **PX4 examples:** `dexi_apriltag` (a Pi Compute Module 4, a downward camera, a tag map sent as odometry at 10 Hz with `EKF2_EV_CTRL` 1; it also uses a flow and range sensor). PX4's precision landing accepts a vision marker but needs a valid global position.
- Shadows and glare are named as failure causes; no measured rates found.

## Place recognition on a Pi 4

- FloppyNet, a binary network of 154 KiB, takes 18 ms an image on a Pi 4 with four threads and scores 84% on a summer-to-winter railway benchmark. A plain gradient-histogram descriptor takes 20 ms.
- **In woodland it is poor:** an older network matched 97% in the same conditions but 37% dry against wet and 10% against night; a large 2026 model reached 60 to 88% in the same direction and 15 to 38% in the reverse direction, and matching five frames in a row lifted that to 88 to 94%.
- **Not found:** Pi 4 timings for the common modern methods.

## Dead reckoning on PX4 from a camera velocity

- PX4 fuses vision velocity from the `ODOMETRY` message only, in the body frame; its docs call vision velocity more reliable than vision position when GPS is also present.
- PX4's own optical-flow path needs a downward camera and a rangefinder, so it cannot be fed from this build's forward camera.
- PX4 has an experimental mode that keeps missions flying through GPS loss when a velocity or position source exists, but it needs GPS at start-up.
- **Not found:** any drift figure for velocity-only fusion on PX4; any report of flow from a forward-tilted camera scaled by barometer height (the nearest is a downward Pi camera with sonar, at 0.04 to 0.08 m/s error); any hobby drone with one camera and a Pi following a route or returning home outdoors without GPS.

## History

- 2026-12-10: page made for the owner's request to work out the best software-only way to rely less on GPS.
