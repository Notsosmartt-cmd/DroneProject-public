---
title: >-
  P6: The adopted vision stack is only in the test scripts, not the node's config files
category: projects
tags: [drone, problem, records]
node: problem
id: P6
area: records
status: done
track: software
sources:
  - "conversation"
created: 2026-12-11T00:36:20Z
updated: 2026-12-11T07:36:04Z
summary: >-
  The adopted vision stack is only in the test scripts, not the node's config files
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# P6: The adopted vision stack is only in the test scripts, not the node's config files

## Problem and evidence

Read 2026-12-10 19:45 while answering the owner's question on what flies. The stack adopted in rounds R011, R014 and R018 (shirt classifier `shirt_cls_v3.2_a_128_s1` at 128 px with the padded crop, torso classifier `shirt_cls_torso1_128_s1` when unsure, YOLO11n at 640 with the squeeze, the per-second lock rule) is passed as arguments by `tools/chain_gazebo_leg.sh` (`ADOPT`). `node/config/sim.conf` and `bench.conf` still say `identity = colour`, `classifier_model =` (empty) and `detector_size = 320`; only the lock rule and the follow limits were written into them. A node started from its config file, as on the drone, would identify by colour.

## Fix

Write the adopted stack into both config files (the models' places on the PC and on the Pi), with `bench.conf` reading the detector's boxes from the AI Camera (`imx500_network`) once it is on the bench (H5); a check in `tools/flight_profile.py --check` (or the chain's gates) that the config files hold the adopted stack; one flight config named for the drone.

## Test and pass mark

A Gazebo set started with no model arguments flies the adopted stack (its log names the models); `--check-pi` agrees.

## History

- 2026-12-10: found while answering the owner (round R024 running).
- 2026-12-10 19:40, on the Pi (1,500 MHz, not throttled, NCNN through Python, 600 calls on 200 crops, `tools/pi_bench/bench_classifier.py`): shirt classifier 14.4 ms median (p95 19.7), torso classifier 14.9 ms (p95 20.5). Not yet run: the node itself on the Pi with both classifiers and the AI Camera's boxes in the loop; add it to this problem's test.
- 2026-12-11 01:50: both config files now hold the adopted stack (`identity = classifier`, the shirt and torso models, `sim.conf` the 640 px detector with the squeeze; `bench.conf` keeps the Pi's 320 px detector until the AI Camera gives the boxes); the Pi synced (`tools/pi_node_sync.sh`, in step, 87 tests pass). The node with both classifiers ran on the Pi: 150.8 ms a frame median, 382 of 390 frames on the wearer (finding 117). Left: a Gazebo set started with no model arguments (round R025).
- 2026-12-11 02:35: done. Round R025 flew the node on its config files alone: hover 5 of 5, follow 3 of 3, logs naming the shirt and torso models and the 640 px detector. `tools/scene_phase6.sh` no longer forces the colour check.
