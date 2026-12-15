---
title: >-
  Finding 117: With the node's own pipeline the lock holds at 2.5 m because of the torso classifier
category: projects
tags: [drone, finding, audit]
node: finding
id: 117
number: 117
status: recorded
sources:
  - "conversation"
created: 2026-12-11T06:57:28Z
updated: 2026-12-11T06:57:28Z
summary: >-
  With the node's own pipeline the lock holds at 2.5 m because of the torso classifier
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 117: With the node's own pipeline the lock holds at 2.5 m because of the torso classifier

*2026-12-11 01:45-02:00. Video test set 2 replayed through the node's own vision pipeline (`vision_replay`, `node/config/sim.conf`: 640 px detector, the per-second lock rule with crossing doubt, the cover guard), every frame at 15 a second; who the lock was on checked against each clip's truth. Replaces [[projects/drone/findings/finding-116-at-2-5-m-the-flying-classifier|finding 116]], which used the older Python scorer.*

## What was found

Frames (of 390 per clip) locked on the wearer / on someone else:

| Clip | adopted (shirt + torso) | shirt classifier alone | v3.5 pilot + torso | colour check |
|---|---|---|---|---|
| back hold | 358 / 0 | 0 / 0 (no lock) | 370 / 0 | 366 / 0 |
| close crossing | 382 / 0 | 0 / 0 | 382 / 0 | 366 / 0 |
| crossing by the print look-alike | 364 / 7 | 0 / **52** | 371 / 0 | 0 / 0 |
| group | 379 / 0 | 284 / 0 | 382 / 0 | 0 / 0 |
| stop and go | 337 / 0 | 297 / 0 | 337 / 0 | 366 / 0 |
| trees in snow | 382 / 0 | 68 / 0 | 382 / 0 | 0 / 0 |
| turn-back | 378 / 0 | 375 / 0 | 381 / 0 | 366 / 0 |
| walk-away at 9 m | 383 / 2 | 383 / 2 | 383 / 2 | 364 / 2 |

1. **The adopted stack locks on the wearer at 2.5 m** in every clip, 86-98% of the frames, with 7 frames (about 0.5 s) on the print look-alike in its crossing and 2 frames at 9 m.
2. **The torso classifier is what makes it work close in.** Without it the shirt classifier alone never locks in the back-hold and close-crossing clips, locks on the snow clip 17% of the time, and follows the print look-alike for 52 frames (3.5 s) and never the wearer in that clip. The second classifier (round R014) is confirmed on moving footage.
3. **The version 3.5 pilot's shirt classifier, with the torso classifier,** does as well as or slightly better than the adopted one here (no frame on the look-alike), unlike its offline scores ([[projects/drone/findings/finding-106-version-3-5s-pilot-loses-targets-to|finding 106]]); with the torso classifier deciding close in, the shirt classifier's weakness there matters less.
4. **The colour check** locks wherever the wearer is alone in their blue, and makes no lock at all when another blue shirt or snow is in the picture, as designed.
5. **Finding 116's "no lock in five of seven clips"** came from the Python scorer: the lock rule of 2026-12-05 and no torso classifier. The classifier's answers it reported stand (the shirt classifier says "can't tell" on 73% of the wearer's frames at 2.5 m).
6. **On the Pi** (cross_close_25, `bench.conf`, its detector at 320 px on the processor, both classifiers): 382 of 390 frames on the wearer, none on anyone else; 150.8 ms a frame median (6.6 a second; detector 116.6 ms, classifiers 33.8 ms), against 119.4 ms (8.4 a second) with the colour check. Not throttled, 47 °C.

## Record

- `tools/audit/results/2026-12-11/video2_node/` (`locks.txt`, the vision logs per setup and clip); tools `tools/score_video_node.sh`, `tools/audit/video_lock_check.py`.
- The Pi run: `vision_replay node/config/bench.conf video_path=cross_close_25.avi`, after `tools/pi_node_sync.sh` (the Pi in step).

## Leads to

[[projects/drone/problems/D10-the-video-test-scores-with-an-older|D10]] done (the video test now scores with the node's own pipeline); [[projects/drone/problems/P6-the-adopted-vision-stack-is-only-in|P6]] (the stack is in the config files and has run on the Pi); [[projects/drone/problems/L4-no-lock-at-the-start-when-the|L4]] (a lock from close behind works with the torso classifier); [[projects/drone/problems/S14-gazebo-has-no-print-look-alike-and|S14]] (the print look-alike: 0.5 s on it with the adopted stack, 3.5 s without the torso classifier); [[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]].
