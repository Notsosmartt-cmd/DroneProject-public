---
title: >-
  F16: The node sometimes crashes as it closes
category: projects
tags: [drone, problem, follow]
node: problem
id: F16
area: follow
status: done
track: software
found_in: 2026-12-12
sources:
  - "conversation"
created: 2026-12-12T15:10:31Z
updated: 2026-12-12T21:28:31Z
summary: >-
  The node sometimes crashes as it closes
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-12
---

# F16: The node sometimes crashes as it closes

## Problem and evidence

In 5 of the 130 flights kept by `tools/follow_places.py` the node ended with a crash after its run was over ("run time reached", Hold already asked for): OpenCV refuses a call made while the program is closing ("Can't fetch data from terminated TLS container"). Found 2026-12-12 in the scores' `node_crashed` column. No flight was affected. On the drone it would spoil a clean stop and leave a core file.

## Fix

Stop and join the vision and ground-flow threads before the program starts to close, whichever way it ends (the normal end, a signal, an early return).

## Test and pass mark

30 short runs of `vision_replay` and of the node with the ground speed on, each ending without a crash.

## History

- 2026-12-12: found; not started.
- 2026-12-12 16:40: cause found and fixed; **it belongs to the simulator's picture feed only** (`node/src/vision/gz_frame_source.cpp`). Gazebo's library hands over pictures on its own threads, and the node neither unsubscribed nor waited for one being handled, so a picture arriving as the program closed was converted after OpenCV had shut down. A memory dump of the old build shows just that (the crashing thread is in `GzFrameSource::on_image`, in `cvtColor`). The source now closes a gate and waits for the picture in hand, then unsubscribes. The drone's camera source already stops its threads. Closings with the PC loaded: old 1 crash in 300, fixed 0 in 300; the count alone would not prove it, the dump and the wait do. Two attempts to force the moment (pictures held 150 ms, the closing held 400 ms) crashed neither build. `vision_replay` got `live_gazebo=true` for this test.
