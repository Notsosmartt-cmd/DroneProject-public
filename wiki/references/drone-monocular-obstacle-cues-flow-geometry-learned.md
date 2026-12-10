---
title: >-
  Monocular obstacle cues beyond depth networks: optical flow and looming, learned avoidance, woodland flights, ground-plane and trunk-width geometry, and braking logic
category: references
tags: [drone, obstacle-avoidance, optical-flow, monocular, forest, braking, research]
sources:
  - conversation:2026-12-10
  - https://ar5iv.labs.arxiv.org/html/2209.06918
  - https://arxiv.org/html/2411.14576v1
  - https://arxiv.org/html/2606.07813
  - https://ar5iv.labs.arxiv.org/html/1211.1690
  - https://arxiv.org/html/2311.14100v1
  - https://ar5iv.labs.arxiv.org/html/2110.05113
  - https://arxiv.org/html/2501.12073v4
  - https://arxiv.org/html/2306.08341
  - https://arxiv.org/html/2511.17299
  - https://docs.px4.io/main/en/computer_vision/collision_prevention.html
  - https://ar5iv.labs.arxiv.org/html/1805.01831
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  Optical-flow and learned single-camera avoidance has flown on small drones, but mostly in rooms, with offboard computers, and with a known blind spot straight ahead; no single-camera method in the sources is shown to see twigs or wires, and no Pi-class onboard monocular network flight was found. Ranging from the trunk base or width has no measured accuracy at drone height.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.55
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Monocular obstacle cues beyond depth networks

> Researched 2026-12-10 by a helper agent. Pages were fetched through a summarising tool, so none was read as raw text end to end; most PDFs did not extract. R = a substantive summary of the whole page or HTML paper, A = abstract page only, S = search snippet only. Several 2026 arXiv items are preprints. Depth networks are on [[references/drone-monocular-depth-networks-on-small-hardware]]; the plan to use this here is [[references/drone-monocular-obstacle-avoidance-for-this-build]].

## Optical flow and looming (growth of an object in the image)

- **Insect-inspired flow flyers** (EPFL): a 10 g flyer at about 1.5 m/s in a 7 by 6 m room with sideways-looking flow detectors; success rates and processor not retrieved (S). TU Delft's flow-divergence work that was read is about **landing**, not avoidance; divergence ran at about 45 Hz on a Bebop 2 (R).
- **The known blind spot.** Flow is smallest along the direction of flight, so a trunk dead ahead produces little flow until close. NanoFlowNet, MinNav and "Seeing Through Pixel Motion" each name the focus of expansion and rotation as failure sources (R). A 2026 preprint reports 93.3% success over 30 forest trials at up to 11.8 m/s using an uncertainty mask for that region (A, compute not stated).
- **Small-platform results:**
  - NanoFlowNet: 5.57 FPS on a Crazyflie's GAP8 at 112 by 160, flying 0.2 m/s; spiralled and had no head-on handling (R).
  - EdgeFlowNet: 22.7 FPS on a Coral Edge TPU; 25 of 30 static-avoidance runs and 17 of 20 unknown-gap runs on a 210 mm quad (R).
  - MinNav (2026): flow network 68 ms at 640 by 480 on a Jetson Orin Nano; 56 of 80 flights (70%) in a netted 11 by 4.5 m room; thin wires left as future work (R).
  - Frontal expansion on an AR.Drone, offboard i7: detected at only about 0.9 to 1.2 m; 93 of 100 avoidances; fails on textureless surfaces and in low light (R).
- **Flow speed on a Pi:** Lucas-Kanade tracking ran 36.6 to 51.7 FPS at 384 by 288 on a Pi 4 (feature count not stated, R). **No Pi 4 timing found for dense flow (DIS, Farneback) or any learned flow network.** Hardware H.264 motion vectors are coarse (16 by 16 blocks) and noisy (R).

## Learned policies from one camera

| System | Sensing and compute | Result | Failure or limit |
|---|---|---|---|
| Trail following (Giusti 2016) | one camera, onboard Odroid (secondary source) | picked trail direction 85% against humans 82% (S) | no obstacle avoidance; dense forest unsolved |
| TrailNet | Jetson TX1, 30 Hz, plus DSO odometry | 2 m/s at 2 m height; stack used about 80% CPU and 100% GPU (R) | featureless trails; near a trail edge it did not turn from branches |
| Learning to fly by crashing | AR.Drone, AlexNet, 11,500 crashes | 27.9 m before collision in a glass-door test against 3.1 m for a depth baseline (R) | humans better in 4 of 6 environments |
| DroNet | 200 by 200 grey image, ResNet-8; PC at 20 FPS | PULP version 6 to 18 FPS on a Crazyflie, **evaluated open loop** (R) | failure modes not found |
| Learned reactive control (Ross 2013) | AR.Drone, offboard GPU, up to 1.5 m/s | about 40 m mean before failure in dense woods against about 80 m for a pilot (R) | 31.7% of failures were branches, leaves or bushes; 29.3% field of view too narrow |
| MonoNav | ZoeDepth on an RTX 4090 offboard, 3 to 4 Hz, Crazyflie at 0.5 m/s | collision rate 0.13 against 0.53 for a baseline; goal 47.4% (R) | video noise and overexposure became phantom obstacles; unseen space treated as free |
| Loquercio 2021 | **not single camera**: depth camera, tracking camera, Jetson TX2 | forest at 7 m/s 8 of 10; 10 m/s about 60% (R) | misses at openings under 1 m; thin branches named a challenge |

**No real flight with a monocular network running onboard a Pi-class computer was found.**

## Woodland work

- A 1153 g under-canopy drone with **stereo cameras** and a Jetson Orin NX at 1 m/s: missions succeeded 7 of 7 and 8 of 9; **thin dry spruce branches caused the stops and the one failure**; stem completeness 79% in the best stand and about 62% in the others (R). A companion preprint: 12 of 15 flights in dense underbrush (A).
- A Faster R-CNN trunk detector used trunk box height as a distance cue and picked the widest gap; 11 flights, accuracy not retrieved (S).
- **No single-camera, drone-height trunk dataset with metric depth was found,** and no reported single-camera trunk range accuracy.

## Geometry cues

- **Ground-plane range to the trunk base.** No measured error from drone height was found. A car paper says a 2 cm error on a 2 m camera height gives about 1% range error, and a 1 degree pitch error gives metre-level error (R). **My own calculation, not sourced:** at 2 m height and 10 m range a 1 degree pitch error is about minus 8% to plus 10%. **My reasoning, not a source:** undergrowth that hides the base makes the range come out too long; slopes break the flat-ground assumption.
- **Range from known width:** the error is the sum of the errors in focal length, true width and pixel width (S). Mean trunk diameter was 17 cm in one stand and 28 cm in another (R), so an assumed diameter carries large error. The plan's tape survey of trunk widths (checkpoint 4) would give the real figures for this site.
- **Sparse points from visual-inertial odometry:** an orchard drone mapped only OpenVINS's sparse points at 5 Hz on a desktop-class Ryzen 7 and flew among thin branches; the paper names thin and textureless objects as unmappable (R). Slow flight gives weak parallax (a forum post, anecdotal).

## Braking logic

- DroNet-style: forward speed is scaled by one minus a smoothed collision probability, with yaw filtered separately (secondary source). PULP-DroNet stops when the smoothed probability passes 0.7; it reports a 400 ms minimum stop time and 0.7 m braking distance at 4 m/s, and says 5 Hz is too slow and 10 Hz works (R).
- PX4's collision-prevention page (R): caps velocity so the drone can stop before a set distance (`CP_DIST`), allows for sensor delay (`CP_DELAY`), blocks directions with no data by default, zeroes horizontal setpoints after 0.5 s of no range data and switches to Hold after 5 s. The companion-computer message path is labelled untested, with testing cited at 4 m/s and 10 Hz messages. **What it applies to is checked against the installed source on [[references/drone-gps-for-boundary-only]].**
- Debouncing: one preprint adds temporal consistency against oscillating decisions (A); a patent describes confirming over two or more scans with a closer emergency threshold (S). **No validated persistence or hysteresis values for vision-based braking were found.**

## Thin obstacles, and why they are missed

Ordinary stereo detected 5% of wire pixels and trinocular stereo with semantics 53% (A). Skydio's engineers say its autopilot struggles with small obstacles at range (R). An event camera reached F1 0.71 on submillimetre wires (A). In the under-canopy trials every difficult-forest flight needed an emergency stop. **No source shows any vision method reliably seeing twigs.** That is a statement about the sources, not a proof that it is impossible: the two better results used other hardware.

Why a single camera struggles (the first line is my arithmetic with an assumed 5 mm twig; the rest is the sources above plus background knowledge, marked):
- **Too thin for the pixels.** A 5 mm twig 2 m away spans about 0.14 degrees. Across the AI Camera's 66 degree view that is about 1.4 pixels at 640 pixels wide, 0.7 at 320, and 4.4 at the full 2028. Networks also shrink the image and work on blocks of pixels, so detail finer than a block is lost.
- **Depth from one image is a learned guess.** Depth networks draw trunks as solid blobs and make branches thick, merged or missing (the forest tests above).
- **The training labels cannot show twigs either** (my reasoning): ground truth usually comes from stereo or lidar, which miss them too.
- **Motion cues are weak for a line.** Only motion across a line is measurable (the aperture problem, background knowledge), and at 0.5 m/s there is little sideways movement; ordinary stereo found only 5% of wire pixels.
- **A single camera infers distance; stereo and lidar measure it,** but even the stereo under-canopy drone stopped for thin dry branches.

## Not found

Dense flow timings on a Pi 4; a monocular network flown onboard a Pi; original DroNet failure modes; a miss rate for thin obstacles with any single-camera method; ranging error for trunks; validated braking thresholds; formal safety guidance beyond vendor warnings.

## History

- 2026-12-10: page made from the research session on boundary-only GPS and monocular obstacle sensing.
