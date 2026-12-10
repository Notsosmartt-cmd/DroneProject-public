---
title: >-
  Virginia Tech drone projects outside the counter-UAS centre: magnetic navigation, camera-and-satellite-map navigation, student camera-and-microphone detection, and the Miageru network-sensing award
category: references
tags: [drone, virginia-tech, gps-denied, magnetic-navigation, acoustic, detection, research]
sources:
  - conversation:2026-12-09
  - https://news.vt.edu/articles/2025/08/vtnsi-advancing-positioning-navigation-with-MGPS.html
  - https://www.vtcrc.com/national-security-institute-field-tests-specialized-navigation-software/
  - https://sensorsportal.com/p_3395.html
  - https://news.vt.edu/articles/2026/04/secret-service-drone-detection-mitigation-project-based-learning.html
  - https://news.vt.edu/videos/y/2026/06/aa5EOaY5jdg.html
  - https://news.vt.edu/articles/2026/10/miageru-project-autonomous-aircraft.html
  - https://vtechworks.lib.vt.edu/items/73ed7343-7163-4294-9dbf-5acdb4154613
  - https://vtechworks.lib.vt.edu/items/7ae70d2b-0a5f-4c20-87d2-684e531eef9e/full
  - https://avweb.com/aviation-news/drones/reliable-robotics-detect-and-avoid-testing/
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  Four Virginia Tech efforts that touch GPS-free flight or drone detection: AstraNav's magnetic-field navigation flown on an aircraft (2025), a camera-plus-satellite-map GNSS fallback tested in simulation at 4.5 to 5.5 m (April 2026), a student camera-and-16-microphone drone detector for the Secret Service (2026), and the $5.6M Miageru award on using mobile networks as sensors (October 2026).
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Virginia Tech drone projects outside the counter-UAS centre

> Researched 2026-12-09 and 2026-12-10. The news pages and the paper's abstract page were read in full by helper agents (a second agent re-read the four most important ones); PDFs were not opened. All of it is the university's or the company's own account. Overview: [[references/drone-vt-purdue-research-2026]]. The counter-drone centre is its own page: [[references/drone-vt-counter-uas-center]]. How the devices work: [[references/drone-gps-free-sensing-explained]].

| Project | Date | Job | GPS stance |
|---|---|---|---|
| AstraNav magnetic navigation (VTNSI) | 2025-09 | a vehicle finds its own position | needs none |
| Offline navigation with CNNs and satellite maps (Uncrewed Systems Lab) | 2026-04-28 | a drone finds its own position when GNSS is lost | needs none; simulation only |
| Student drone detector for the Secret Service | 2026-04 to 06 | a ground node finds a drone | each node has a GPS receiver |
| Miageru | 2026-10-19 | find aircraft in low-altitude airspace | not stated |

## 1. Magnetic-field navigation (AstraNav, tested with VTNSI)

- **What:** AstraNav's patented software, called M-GPS, takes position from the Earth's magnetic field using magnetic sensors already on the vehicle. The article says it needs no added hardware and no radio signals.
- **What was done:** the National Security Institute's Mission Systems Division and the Aerospace and Ocean Engineering department built a payload that ran the software on an aircraft in flight. The article says it reached GPS-level accuracy and gives no figures, test dates or sites.
- **Aim:** underwater uncrewed vehicles, uncrewed aircraft and crewed aircraft first; wearables, headsets and phones later. AstraNav pays for the Blacksburg work; no amounts are given.
- **Posted:** 2025-09-15 (the address says 2025/08) and reposted by VTCRC on 2025-09-16. The sensor model is not named.

## 2. Camera and satellite map, as a GNSS fallback

- **Paper:** "Towards Offline Navigation for Small UAVs Using Lightweight CNNs and Satellite Maps", Kempf, Umansky and Kochersberger, VT Uncrewed Systems Laboratory (Kempf also at TU Darmstadt), *Sensors & Transducers* vol. 272 issue 1, published 2026-04-28. Abstract page read; the PDF was not.
- **Method, per the abstract:** a lightweight vision module for when satellite positioning is spoofed or jammed. An ensemble of small neural networks, working with offline satellite maps, outputs a 2D position offset and its uncertainty, and those are fed into PX4's own Extended Kalman Filter alongside the inertial data. The keywords include cross-view geolocalisation; **inferred, not stated:** the networks compare what the camera sees with the stored satellite image.
- **Result:** a 95% position error (R95) of about 4.5 to 5.5 m, **from software-in-the-loop simulation** with Kentland Farm terrain, not from flight. Drift stays bounded over low-texture ground; signal-loss cases "reveal stability limitations" with no figures. A hardware platform is presented for later flight tests.
- **Not stated:** the camera, the flight computer, timing, or any funding.

## 3. Student drone detector for the Secret Service

- **What:** a graduate project-based-learning class built a combined audio and video detector (article 2026-04-30; video 2026-06-02). The article says it does **not** rely on detecting radio frequencies.
- **Devices per node (video transcript):** a 16-microphone MEMS array that gives the direction of arrival and feeds a trained model that decides whether a sound is a drone; a Basler ace camera on a programmable gimbal that turns by itself to track; a GPS receiver and a magnetometer (a compass) that tell the node where it is and which way it faces. The demonstration ran on laptops powered by one generator.
- **Combining nodes:** when two or more nodes detect a drone at once, their data is used to triangulate its position. How audio and video are fused is not said.
- **GPS:** detection itself needs none, but each node uses GPS for its own position and heading. Whether the system works without it is not stated.

## 4. Miageru, the $5.6M network-sensing award

- **What:** announced 2026-10-19, led by the Commonwealth Cyber Initiative and Virginia Tech with NEC, NTT e-Drone Technology and Kuwadate (some technology from Nexcepta), funded by the National Science Foundation's VINES programme and Japan's NICT. The aim is detecting and monitoring autonomous aircraft in low-altitude airspace to protect small airports and utilities. The article says conventional airspace surveillance can cost over $30 million.
- **How it works:** the article's only statement is that 5G and later mobile networks can act as a distributed sensor array, under the heading integrated sensing and communication, a 6G idea. No device, mechanism or date is given. **Background, not in the article:** this usually means the network's own radio signals and their reflections do the sensing.
- **Test places:** the Drone Park, a 1.5-mile outdoor 5G testbed on campus, and the Kentland aerial systems lab. GPS resilience is listed as a research area.

## Other items found

- A *Navigation* paper, accepted 2025-12-30, locates a GNSS spoofing transmitter from one low-orbit satellite pass (abstract only). It concerns spoofers, not drone flight.
- A 2025-11 master's thesis on 5G localisation of drones and a 5G testbed at Wireless@VT; trajectory planning cut localisation uncertainty by up to 30% (abstract only).
- A 2024 paper (outside the period) flew a quadrotor with a LoRa 868 MHz receiver to find a stand-in jammer from signal strength.
- AVweb, 2026-04-09: Reliable Robotics flew detect-and-avoid tests in California "in collaboration with" the Mid-Atlantic Aviation Partnership. It is not led by Virginia Tech and says nothing on how detection works.

## Not found

No 2025 to 2026 page ties the Hume Center to drone detection or GPS-free navigation (its news list shows titles only). No page of the Kentland aerial systems lab itself. No radar, acoustic or radio drone-detection page from Electrical and Computer Engineering except Miageru. No test result from the counter-drone centre.

## What applies here

- Item 2 is the closest to this build in kind (one camera, software). It needs a downward view of the ground and a stored satellite image, and its error is metres in simulation, so it would keep a drone in an area, not steer between trunks. Compare [[references/drone-forest-simulation-and-gps]]. Nothing was flown.
- Magnetic navigation needs no camera but is a company's product with no published figures.

## Sources

| Page | Date | Read |
|---|---|---|
| VT News, "National Security Institute field-tests specialized navigation software" | 2025-09-15 | in full |
| VTCRC repost of it | 2025-09-16 | in full |
| *Sensors & Transducers* listing, offline navigation paper (`sensorsportal.com/p_3395.html`) | 2026-04-28 | abstract page in full; PDF not read |
| VT News, Secret Service project article | 2026-04-30 | in full |
| VT News video page and transcript | 2026-06-02 | in full |
| VT News, Miageru article | 2026-10-19 | in full |
| VT Libraries thesis page and *Navigation* spoofer page | 2025-11-24; accepted 2025-12-30 | abstracts only |
| AVweb, Reliable Robotics detect-and-avoid | 2026-04-09 | in full |

Sources disagree on small points, such as how many FAA-designated UAS test sites there are (nine in a 2026 VT page; seven in a 2024 VT page and a 2026 Cardinal News piece).

## History

- 2026-12-10: page made from the research session that produced [[references/drone-vt-purdue-research-2026]].
