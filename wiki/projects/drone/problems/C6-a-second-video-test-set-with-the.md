---
title: >-
  C6: A second video test set with the corrected shirt and heads
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C6
area: data-candidate
status: done
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-066-every-motion-capture-posed-person-has]]"
    type: derived_from
  - target: "[[projects/drone/findings/finding-070-from-behind-the-label-rule-calls]]"
    type: derived_from
track: software
blocked_by: ""
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-11T06:43:03Z
summary: >-
  A second video test set (test only) rendered with the corrected shirt and heads
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C6: A second video test set with the corrected shirt and heads

**Status:** open (in version 3.5, agreed 2026-12-10) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** with the next version · **Who:** software (an agent can close it); waits for D1

## Candidate

A second video test set (test only) rendered with the corrected shirt and heads

## Evidence

Found 2026-12-09 13:15. findings 66 and 70: the present set carries the head tilt

## Tested so far

not yet

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: idea).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).
- 2026-12-10 19:00: rendering (`synthetic_data/videotest_v2_2026-12-10_goal_follow`, eight clips in `scenarios/videotest_v2/`: back hold, close crossing, a crossing by the blue shirt with another print, a group, stop-and-go, trees in snow, a turn-back at 2.5 m, and walking away at 9 m as the link to set 1). Test only. It gives the first test of a classifier and the detector on moving footage at the follow goal, with the look-alike crossing close in, which Gazebo cannot give ([[projects/drone/findings/finding-109-gazebo-cannot-rank-shirt-classifiers|finding 109]]); every classifier, the adopted one first, is scored on it.
- 2026-12-10 19:15, before any frame was rendered: the back-hold clip's place search had been cut off by the PC's stop at 03:18, leaving its progress file as NUL bytes, so every later planning failed; `env_video.py` now searches again when the file is damaged. The close-crossing clip found no place in Desert Highway in 6,000 tries and moves to Summer Garden (`scenarios/videotest_v2/cross_close_25.json`). Each clip is 26 s at 15 frames a second (390 frames), 3,120 frames in all.
- 2026-12-10 20:29 (the owner: use the AMD card): `video_queue.py` gained `--hip-workers` and `--hip-clips`; the three Desert Highway clips (back hold, turn-back, walk-away at 9 m, 1,170 frames) render on the AMD card with HIP-RT, the five others (1,950 frames) on two RTX processes, so each clip comes from one card. No AMD process starts while Gazebo runs.
- 2026-12-10 22:20: measured over the first 95 minutes, the AMD card rendered the Desert Highway clip at about 2.2 frames a minute against about 9.5 for the two RTX processes together (far slower than its still-image speed in finding 67). The two desert clips not yet started (turn-back, walk-away) moved to the RTX processes; the AMD card finishes only the back-hold clip it had begun, so each clip still comes from one card. At 22:20, 1,117 of 3,120 frames were done.
- 2026-12-11 01:42: done; rendered (3,120 frames) and scored ([[projects/drone/findings/finding-116-at-2-5-m-the-flying-classifier|finding 116]]).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-066-every-motion-capture-posed-person-has|finding 66]], [[projects/drone/findings/finding-070-from-behind-the-label-rule-calls|finding 70]]
