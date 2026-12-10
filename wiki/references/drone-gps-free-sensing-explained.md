---
title: >-
  GPS-free drone sensing, one device at a time: how a drone finds its own position, and how a ground system finds a drone
category: references
tags: [drone, gps-denied, lidar, imu, motion-capture, radar, rf, sensors, explainer]
sources:
  - conversation:2026-12-09
  - https://github.com/hku-mars/FAST_LIO
  - https://arxiv.org/abs/2107.06829
  - https://github.com/hku-mars/SUPER
  - https://github.com/hku-mars/SUPER-Hardware
  - https://www.science.org/doi/10.1126/scirobotics.ado6187
  - https://engineering.purdue.edu/PURT
  - https://news.vt.edu/articles/2026/08/nation-s-drone-defenses-bolstered-by-new-center.html
  - https://news.vt.edu/articles/2025/08/vtnsi-advancing-positioning-navigation-with-MGPS.html
  - https://sensorsportal.com/p_3395.html
  - https://news.vt.edu/videos/y/2026/06/aa5EOaY5jdg.html
created: 2026-12-09T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  Plain explanations of the sensors that appear in Virginia Tech and Purdue drone work and in the forest-tracking demo's software: IMU, lidar, lidar-inertial odometry, motion capture, magnetic and camera-to-satellite-map matching, radio-frequency detection, radar, cameras and microphones, with what each needs, what each cannot do, and whether GPS is involved.
provenance:
  extracted: 0.45
  inferred: 0.5
  ambiguous: 0.05
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-09
---

# GPS-free drone sensing, one device at a time

> Written 2026-12-09. The lidar-inertial parts come from the FAST-LIO and SUPER repositories (README and parts list read in full) and the FAST-LIO2 abstract (search summary only). The ground-detection parts (radio, radar, camera, sound) and the explanation of how an IMU works are **general background knowledge, not from a fetched source**, and are marked so. Overview: [[references/drone-vt-purdue-research-2026]]. This build's own camera pipeline: [[references/drone-vision-tracking-landscape]]; GPS error under trees: [[references/drone-forest-simulation-and-gps]].

"GPS-free drone detection" can mean two different jobs, and the sources cover both:

- **A. The drone finds its own position and what is around it** without satellites (sections 1 to 6).
- **B. A ground system finds a drone** (sections 7 to 9). Detecting a drone needs no GPS at all; GPS only matters for timing and for placing the result on a map.

## A. On the drone

### 1. IMU (inertial measurement unit)
- **Measures:** turn rate (gyroscopes) and acceleration (accelerometers), hundreds of times a second.
- **How it gives position:** integrate the turn rate to get attitude, then integrate acceleration twice to get velocity and position. *(background)*
- **Limit:** the small errors add up, so position drifts within seconds to minutes. It is the fast, short-term part of every GPS-free method below, never the whole answer. The flight controller already has one.

### 2. Lidar (laser ranging)
- **Measures:** fires laser pulses and times the reflections; each return is a 3D point with a range. A scan is a cloud of points around the drone. *(background)*
- **On the SUPER drone:** one Livox MID360 (parts list). The SUPER paper's summary says obstacles are detected out to about 70 m (search summary only).
- **Limit:** gives shape, not identity. It sees a trunk, not a person in a blue shirt. Adds weight and power, and a drone built without one cannot use it.

### 3. Lidar-inertial odometry (FAST-LIO2, HKU MaRS Lab)
- **What it is:** software that turns lidar scans plus IMU readings into the drone's position and a map as it flies.
- **How it works (README and abstract):**
  1. The IMU predicts where the drone has moved since the last scan, and that prediction is used to straighten the scan (the drone moved while the laser swept).
  2. The raw points are matched directly to the map built so far, with no hand-picked corner or edge features.
  3. A tightly coupled iterated Kalman filter repeats the match and corrects the position estimate until it settles.
  4. New points are added to the map through an incremental k-d tree (ikd-Tree) so lookups stay fast; the authors report odometry and mapping at up to 100 Hz.
- **It runs on small computers:** the README lists ARM boards including a Raspberry Pi 4B with 8 GB, and many lidars (spinning and solid-state).
- **Limit:** it tracks motion relative to where it started, so it drifts slowly and has no absolute position unless something else supplies one. It needs enough structure in view; an empty field or a long smooth wall gives it little to match.

### 4. Planner on top (SUPER, HKU MaRS Lab, Science Robotics 2025)
- **Purpose:** fly fast through clutter using only onboard sensing.
- **Idea (search summary of the paper):** each planning cycle makes two paths, one through space already seen to be free (the safe fallback) and one that also uses unseen space (faster). The drone follows the fast one while the safe one is always available. Reported results: speeds above 20 m/s, thin obstacles of 2.5 mm avoided, a 35.9 times lower failure rate than the baselines.
- **Airframe from the parts list:** 280 mm wheelbase, four T-Motor F90 motors, 7-inch props, 6S battery, a PX4-compatible flight controller (NxtPx4), and an Intel NUC as the onboard computer. The planner sends commands to the flight controller, the same arrangement this build uses with MAVLink.

### 5. Motion capture (Purdue PURT)
- **Measures:** several cameras around the room see markers on the drone and triangulate its position and orientation many times a second. *(background)*
- **Role at Purdue:** a position reference for developing navigation algorithms indoors; the page calls it far more accurate than GPS (no measurement given).
- **Limit:** only works inside the instrumented room. It is a measuring stick for a test, not something a drone carries.

### 6. Matching what the drone senses to a stored map
Two Virginia Tech projects ([[references/drone-vt-navigation-and-detection-projects]]) work this way, and neither needs a transmitter.
- **Earth's magnetic field (AstraNav's M-GPS, flown with Virginia Tech's National Security Institute).** The article says position comes from the Earth's magnetic field using magnetic sensors already on the vehicle. **Background:** the field strength and direction vary from place to place, so a reading taken while moving can be matched against a stored map of the field to find where you are. The article gives the company's claim of GPS-level accuracy and no figures. Limit: needs the map, and a field map is only as good as its survey.
- **Camera against a satellite image (Virginia Tech Uncrewed Systems Lab).** Small neural networks compare the drone's view with offline satellite maps and output a 2D offset with an uncertainty; the flight controller's own Extended Kalman Filter blends that with the inertial data. Reported 95% error is 4.5 to 5.5 m in simulation only. Limit: needs a stored image of the area and a camera that can see the ground, and it is a metres-scale fix.

## B. On the ground, finding a drone

All four below detect a drone with no help from GPS. *(background, not from a fetched source, except where a Virginia Tech statement is cited.)*

### 7. Radio-frequency detection (passive)
- **Measures:** receivers listen on the bands drones use (control links, video links, Wi-Fi and Bluetooth style broadcasts) and recognise a drone by its protocol or signal pattern; several antennas or stations give a bearing or a location.
- **Limit:** sees only drones that transmit. Virginia Tech's 2026 article says drones can fly undetected by radio-frequency systems, and its 2025 article notes the problem of finding one among phones and Wi-Fi on the same bands.

### 8. Radar
- **Measures:** sends out radio waves and times the echo (range) and its frequency shift (speed toward or away). The small spinning blades add a distinctive flutter that helps separate a drone from a bird.
- **Limit:** a small plastic drone is a weak echo; clutter near the ground and short ranges are the problem. Detects drones whether or not they transmit.
- **At Virginia Tech:** an Echodyne radar was shown at the counter-drone centre's opening and is to sit on a hilltop platform ([[references/drone-vt-counter-uas-center]]). Nothing is said about how it is used.

### 9. Cameras (visible and infrared) and microphones
- **Camera:** the same detector-and-tracker pipeline as [[references/drone-vision-tracking-landscape]], pointed at the sky. Good for identifying and following, short for range, and weather and background limit it.
- **Microphone array:** the delay between microphones gives a bearing to the rotor noise. Very short range, and wind and traffic hide it.
- **At Virginia Tech:** a student detector for the Secret Service uses a 16-microphone array (direction of arrival, plus a trained model that decides drone or not) and a Basler ace camera on a self-aiming gimbal. Each node also carries a GPS receiver and a magnetometer so it knows where it is and which way it faces, and two nodes seeing the same drone give a triangulated position ([[references/drone-vt-navigation-and-detection-projects]]).

## Which needs what

| Device | Where | Measures | Needs GPS | Works indoors | Named in |
|---|---|---|---|---|---|
| IMU | on the drone | turn rate, acceleration | no | yes | every GPS-free method |
| Lidar | on the drone | range to surfaces | no | yes | SUPER parts list |
| Lidar-inertial odometry | on the drone | own motion and a map | no | yes | forest demo software, [[references/drone-purdue-forest-tracking-demo]] |
| Motion capture | in the room | marker position | no | only in its room | [[references/drone-purdue-facilities-and-tsunomi]] |
| Magnetic matching | on the drone | local field strength | no | not stated | [[references/drone-vt-navigation-and-detection-projects]] |
| Camera against satellite image | on the drone | what the ground looks like | no | no (needs a view of the ground) | [[references/drone-vt-navigation-and-detection-projects]] |
| Radio detection | on the ground | transmitted signals | no (shared time helps a network) | yes | [[references/drone-vt-counter-uas-center]] |
| Radar | on the ground | echoes | no | no | VT centre (display radar); Purdue's TSUNOMI as a possible pairing |
| Camera, microphones | on the ground | images, sound | no for detecting; the VT student nodes use GPS for their own position | yes | [[references/drone-vt-navigation-and-detection-projects]] |

## History

- 2026-12-09: page made from the research session that produced [[references/drone-vt-purdue-research-2026]].
