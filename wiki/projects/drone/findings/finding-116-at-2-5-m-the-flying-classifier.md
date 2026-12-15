---
title: >-
  Finding 116: At 2.5 m the flying classifier cannot confirm the wearer on video
category: projects
tags: [drone, finding, audit]
node: finding
id: 116
number: 116
status: superseded
sources:
  - "conversation"
created: 2026-12-11T06:42:47Z
updated: 2026-12-11T06:42:47Z
summary: >-
  At 2.5 m the flying classifier cannot confirm the wearer on video
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# Finding 116: At 2.5 m the flying classifier cannot confirm the wearer on video

> **Superseded 2026-12-11 by [[projects/drone/findings/finding-117-with-the-nodes-own-pipeline-the|finding 117]]:** the "no lock" came from the older Python scorer (problem D10). With the node's own pipeline and the torso classifier the lock holds at 2.5 m. The classifier's answers below stand.

*Scored 2026-12-11 01:38-01:42 on video test set 2 ([[projects/drone/problems/C6-a-second-video-test-set-with-the|C6]]): eight clips of 26 s, seven at the goal follow (2.5 m behind, 2 m up) and one walking away at 9 m; 640 px detector, every second frame (7.5 a second, near the Pi's 7.7).*

## What was found

| Clip | perfect answers | v3.2 (flying) | v3.5 pilot | v3.3 pilot |
|---|---|---|---|---|
| back hold | 98% | 0% (no lock) | 0% | 1% |
| close crossing | 100% | 0% | 0% | 78% |
| crossing by the print look-alike | 100% | 0% | 0% | 80% |
| group | 98% | 0% | 0% | 57% |
| stop and go | 100% | 76% | 0% | 58% |
| trees in snow | 98% | 18% | 0% | 9% |
| turn-back | 98% | 95% | 58% | 94% |
| walk-away at 9 m | 100% | 100% | 100% | 100% |

*Share of the frames with the target in view that are locked on the target.*

- **Wrong locks: none** for any classifier in any clip. No classifier followed the look-alike or anyone else.
- **The detector is not the cause:** it boxed the target in 97-100% of frames in every clip.
- **The classifier is the cause.** On the frames whose truth label is "target" (the print readable by the label rule; 1,139 frames), the flying classifier (version 3.2, whole-person crop, 128 px) says "target" on 24%, "can't tell" on 73%, "not target" on 3%. In the five clips where it never locked it says "can't tell" on 92-100% of the target's frames. At 9 m it says "target" on 83%. The version 3.3 pilot says "target" on 37%; the version 3.5 pilot on 19%.
- **Every real classifier fails the "lock within 3 s of the first clear front view" mark;** all keep the lock through back views once it is made.

This measures on moving footage what findings 71 and 114 traced on stills: the classifier flying now was trained 4-28 m from the person and, close in, answers "can't tell" to a person whose print the label rule calls readable. It holds a lock it already has (the turn-back and stop-and-go clips, which begin farther out) but cannot make one at 2.5 m.

**Read with care:** this scorer runs the lock rule of 2026-12-05 and no torso classifier ([[projects/drone/problems/D10-the-video-test-scores-with-an-older|D10]]). The node's per-second rule and the torso classifier, which answers "target" on about half of the close back views in Gazebo, may lock where this scorer does not. The Gazebo follow sets lock at up to 10 m before closing in, so they never asked for a lock at 2.5 m.

## Record

- `tools/audit/results/2026-12-11/video2/` (per model and clip: `metrics.json`; `summary.json`; `table.txt` from `tools/audit/video2_table.py`); script `tools/score_video2_20261211.sh`; models `runs/audit/scoreboard/cls_v3.2_a_128/seed1`, `cls_v3.5_pilot1_192/seed5`, `cls_v3.3_pilot1_192/seed1`.

## Leads to

[[projects/drone/problems/L4-no-lock-at-the-start-when-the|L4]] (no lock at the start from close behind), [[projects/drone/problems/D10-the-video-test-scores-with-an-older|D10]] (score with the node's own pipeline and the torso classifier), [[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]] (the next version must give the classifier confirmable target crops at 2-4 m), [[projects/drone/problems/D9-version-3-5s-changes-were-never-tested-one|D9]].
