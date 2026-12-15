---
title: >-
  Finding 136: Turning the whole camera picture costs 2.2 to 11 ms on the Pi; turning boxes, crops or the shrunken picture costs 0.002 to 0.3 ms, and the camera's chip cannot turn it
category: projects
tags: [drone, finding, audit]
node: finding
id: 136
number: 136
status: recorded
sources:
  - "conversation"
created: 2026-12-12T01:27:04Z
updated: 2026-12-12T01:27:04Z
summary: >-
  Turning the whole camera picture costs 2.2 to 11 ms on the Pi; turning boxes, crops or the shrunken picture costs 0.002 to 0.3 ms, and the camera's chip cannot turn it
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# Finding 136: Turning the whole camera picture costs 2.2 to 11 ms on the Pi; turning boxes, crops or the shrunken picture costs 0.002 to 0.3 ms, and the camera's chip cannot turn it

## What was found

Measured 2026-12-11, about 20:20, on the owner's Pi 4 (one core pinned with `taskset -c 2`, OpenCV 4.6.0, NCNN, `g++ -O3`), on a 1280 by 960 I420 picture, median of 300 runs each. The 90 degree turn the mount needs (anticlockwise, right edge to the top). The earlier figure of "about 3 ms" (finding 135, taken with ffmpeg) was one point on this range, not the cost of the node's own method.

| What is turned | Median |
|---|---|
| Already done for every frame: copying the three planes out of the camera's buffer | 0.69 ms |
| Already done when the pipeline takes a frame: I420 to BGR conversion (one core; 3.4 ms on four) | 7.1 ms |
| **The whole BGR picture, `cv::rotate`** (the obvious first version) | **11.3 ms** |
| The three I420 planes, `cv::rotate` each (convert after) | 5.4 ms |
| The gray plane only, `cv::rotate` | 3.8 ms |
| The three planes, one scalar tiled pass (could replace the copy above) | 2.9 ms |
| The three planes, NEON 16 by 16 register transposes (could replace the copy above) | **2.2 ms** (the gray plane alone 1.45 ms) |
| The picture shrunk to 320 by 240 (the Pi's detector needs this anyway), then `cv::rotate` | 2.4 ms + 0.19 ms |
| The same, with `ncnn::kanna_rotate_c3` (NEON; type 8 equals the anticlockwise turn) | 2.4 ms + **0.12 ms** |
| A 128 by 128 crop (the shirt classifier's input), turned | 0.05 ms |
| A 200 by 400 or 400 by 200 person crop, turned | 0.29 to 0.33 ms |
| One box mapped from the sensor's picture to the upright picture | **about 2 ns** |

- **Why a turn is slow:** it is a transpose. Rows are read in order but every written byte lands in a different row, 960 bytes from the last, so each store touches a new cache line. The work is the memory system's, not arithmetic: even with NEON the floor on one core is 2.2 ms for 1.84 MB, three times a plain copy. OpenCV's `rotate` on BGR moves twice the data (3.7 MB) and does the turn in two passes (transpose, then flip).
- **The camera's chip cannot do it.** Picamera2 accepted a request for a transpose (needed for any 90 degree turn) and silently gave back the identity transform with the picture unchanged; `rpicam-hello --rotation 90` stops with "transforms requiring transpose not supported". A 180 degree turn (both flips) is accepted. So there is no hardware turn, and none on the sensor.
- **What follows:** do not turn the full picture. The node needs a turned picture only in three places, and each is cheap: the boxes (a formula, nanoseconds), the crops it classifies (0.05 to 0.3 ms), and, if the Pi's own detector is used, the shrunken picture (0.12 ms). Recording keeps the raw picture and the PC turns it afterwards, as `tools/overlay_run.py` already draws afterwards. A whole-picture turn would add 11 ms (naive) or about 1.5 ms (NEON replacing the copy) to every frame.
- **Limits:** one pinned core; the picture is random noise (the cost does not depend on content); nothing here is wired into the node; the NEON turn was not tuned further and is memory-bound.

## Record

- Source: `tools/pi_bench/rotbench.cpp`; build on the Pi with `g++ -O3 rotbench.cpp -o rotbench $(pkg-config --cflags --libs opencv4) -I/usr/local/include -L/usr/local/lib -lncnn -fopenmp -lpthread`, run as `OMP_NUM_THREADS=1 taskset -c 2 ./rotbench`. Its own turn and the NEON turn are checked equal to `cv::rotate` on the gray plane, and the NCNN turn type is checked against it.
- Full output (one core, then four cores, temperature and throttle flags): `tools/audit/results/2026-12-11/rotbench_pi.txt`.
- The transpose test: `~/camera_tests/transform_test.py` on the Pi (Picamera2 `Transform(transpose=1)` with and without a flip) and `rpicam-hello -n -t 1000 --rotation 90`.

## Leads to

[[projects/drone/problems/F10-the-node-cannot-read-a-camera-rolled|F10]] (the roll setting, now designed around this) · [[projects/drone/problems/D11-the-cameras-own-detector-sees-people-sideways|D11]] · [[projects/drone/findings/finding-135-a-person-seen-sideways-is-found|finding 135]] · [[references/drone-camera-mount-as-built]].
