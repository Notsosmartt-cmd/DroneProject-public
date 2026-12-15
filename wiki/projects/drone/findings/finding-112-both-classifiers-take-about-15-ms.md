---
title: >-
  Finding 112: Both classifiers take about 15 ms a crop on the Pi
category: projects
tags: [drone, finding, audit]
node: finding
id: 112
number: 112
status: recorded
sources:
  - "conversation"
created: 2026-12-11T01:24:39Z
updated: 2026-12-11T01:24:39Z
summary: >-
  Both classifiers take about 15 ms a crop on the Pi
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 112: Both classifiers take about 15 ms a crop on the Pi

*Measured 2026-12-10 19:40 on the Pi 4 (1,500 MHz, not throttled, 37-44 °C), NCNN through Python, 600 calls on 200 crops after 30 warm-up calls, `tools/pi_bench/bench_classifier.py`.*

## What was found

| Model | Weights (NCNN) | Input | Median | 95% under |
|---|---|---|---|---|
| shirt classifier `shirt_cls_v3.2_a_128_s1` | 6.1 MB | 128 px | 14.4 ms | 19.7 ms |
| torso classifier `shirt_cls_torso1_128_s1` | 6.1 MB | 128 px | 14.9 ms | 20.5 ms |
| for size: person detector YOLO11n | 10.5 MB | 640 px | (runs on the AI Camera in flight) | |

Both are YOLO11n-cls (a small convolutional network with one attention block, a 1,280-channel head, average pooling and a three-way output), started from the published ImageNet weights and trained on the rendered crops. With the detector on the AI Camera, both classifiers on one person cost about 30 ms of a frame. The torso classifier runs only when the shirt classifier is unsure and the person is at least 200 px tall (adopted in round R014, 2026-12-10 05:18-05:56).

Not yet run: the node itself on the Pi with both classifiers and the camera's boxes in the loop; the Gazebo "Pi-speed" sets only imitate the Pi's timing on the PC.

## Record

- Output of the two runs printed to the session (JSON per model); models in `~/bench/models` and `~/models` on the Pi.

## Leads to

[[projects/drone/problems/P6-the-adopted-vision-stack-is-only-in|P6]] (the adopted stack into the config files, and the node with both classifiers on the Pi as its test).
