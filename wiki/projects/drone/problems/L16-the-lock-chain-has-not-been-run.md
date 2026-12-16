---
title: >-
  L16: The lock chain has not been run on the real clips
category: projects
tags: [drone, problem, lock]
node: problem
id: L16
area: lock
status: done
track: software
found_in: the flight and footage review of 2026-12-15
sources:
  - "conversation"
created: 2026-12-15T17:06:10Z
updated: 2026-12-16T15:36:19Z
summary: >-
  The lock chain has not been run on the real clips
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# L16: The lock chain has not been run on the real clips

## Problem and evidence

On the real footage of 2026-12-12 only single crops were scored ([[projects/drone/findings/finding-166-the-shirt-model-agreed-with-132|finding 166]]). The detector, the tracker and the lock rule, as the node runs them, have not seen the clips. 973 of 1,215 sampled frames had a person proposal; the rest are unchecked. The mall clips hold many other people, the case the lock has to refuse.

## Fix

The six clips through the node's own pipeline (`tools/score_video_node.sh`, as video test set 2 is scored), turned to the mounted camera's shape. Who the wearer is comes from the reviewed crops and a few more labelled seconds a clip. Reference only: the clips are one day, and no rule is tuned on them without saying so.

## Test and pass mark

A table a clip: the share of the wearer's visible time with the lock on them, the number and length of locks on anyone else, the drops. No pass mark until a second day of footage exists.

## History

- Found 2026-12-15 while the work order was checked against the flight and footage review. Not weighed against the list yet.
- 2026-12-15, later: the wearer's box in each sampled frame is now labelled (`frames.csv` of the pool `real_2026-12-12`, [[projects/drone/findings/finding-204-the-real-footage-is-labelled-4|finding 204]]), so the lock can be scored against it.
- 2026-12-16: taken up. `bash tools/audit/real_lock.sh NAME [BUILD]` turns each clip upright, pads it to the camera's 3:4 shape at 10 pictures a second, runs it through the node's own pipeline (`vision_replay`, `node/config/sim.conf` unchanged) and scores the lock once a second against the labels (`tools/audit/real_lock_score.py`). Picture 10 n is labelled second n; the scorer checks that on the pictures themselves. Run `first5` waits for the flight tests. It is a phone at eye level on one day: a reference, and no rule is tuned on it.
- 2026-12-16, 10:35: done. Lock on the wearer 67% of the time they are in view (96% alone in the open, 36 to 51% in the mall), on somebody else 26 of 1,211 seconds: [[projects/drone/findings/finding-217-on-the-real-clips-the-lock|finding 217]]. New problem L17.
