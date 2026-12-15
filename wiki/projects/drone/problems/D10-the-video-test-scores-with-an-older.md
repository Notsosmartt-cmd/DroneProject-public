---
title: >-
  D10: The video test scores with an older lock rule and no torso classifier
category: projects
tags: [drone, problem, data]
node: problem
id: D10
area: data
status: done
track: software
sources:
  - "conversation"
created: 2026-12-11T06:18:15Z
updated: 2026-12-11T06:57:57Z
summary: >-
  The video test scores with an older lock rule and no torso classifier
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# D10: The video test scores with an older lock rule and no torso classifier

## Problem and evidence

`sim/shirt_render/video_eval.py`, which scores a classifier on the video test sets, runs the lock-and-remember rule of 2026-12-05 (evidence decaying with a 20 s half-life, lock at +4, drop at -3) and the whole-person crop only. The node has since adopted the per-second rule with crossing doubt (R011), the tracker's cover guard (R010) and the torso classifier when unsure (R014). So the video test judges classifiers under a lock the drone no longer flies. Read 2026-12-11 01:20 while preparing video test set 2's scoring.

## Fix

Run the node's own vision pipeline over the clips (the node's `vision_replay` reads frames from files) instead of the Python copy, or bring the Python copy level with the node and check both on the same clip.

## Test and pass mark

The same clip scored by the replay and by the node in Gazebo-free playback gives the same locks frame for frame.

## History

- 2026-12-11: found while scoring video test set 2; that scoring runs with the older rule and is read with this in mind.
- 2026-12-11 02:00: done. `tools/score_video_node.sh` runs the node's own pipeline on each clip and `tools/audit/video_lock_check.py` checks who the lock is on (finding 117). `video_eval.py` stays for the classifier's per-frame answers only.
