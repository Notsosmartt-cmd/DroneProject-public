---
title: >-
  C14: More variation in the shade of blue in training
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C14
area: data-candidate
status: dropped
lane: a training recipe
relationships:
  - target: "[[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not]]"
    type: derived_from
track: software
blocked_by: ""
verdict_for: 3.7
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-18T08:04:55Z
summary: >-
  More variation in the shade of blue in training (hue jitter is 0.008 of the colour circle; tools/audit/scoreboard.py TRAIN)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C14: More variation in the shade of blue in training

**Status:** dropped 2026-12-18 with the approval of data version 3.7; (idea) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** a training recipe, no new version · **Who:** software (an agent can close it)

## Candidate

More variation in the shade of blue in training (hue jitter is 0.008 of the colour circle; `tools/audit/scoreboard.py` TRAIN)

## Evidence

Found 2026-12-09 21:55. finding 80: the Gazebo figure's back is called "not target" 62-85% at a size where rendered backs are 20-27%, and its blue is rendered without the renders' tone curve; the cause is not measured

## Tested so far

Five-seed training and offline scoring already exist for v3.2 at three hue ranges and v3.5 at the default and 0.06. On the new real reference crops, wider jitter raised mean target ranking at matched false acceptance but slightly lowered target acceptance at saved thresholds. Seed ranges overlap. On the saved Gazebo figure sequence hue 0.06 accepted two fewer side crops across five seeds. The lightweight reference checks do not warrant a recipe change. [[projects/drone/findings/finding-170-wide-hue-jitter-did-not-improve|170]].
- 2026-12-17 ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]): on the real photos the hue of the cloth shows no effect on misses (63 / 69 / 70% by thirds; the third nearest the rendered hue is found least) while its brightness is the strongest effect of all. Wider hue in training stays out of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]]; T7 of [[projects/drone/plan/training-tests|the training tests]] brightens the cloth instead.
- 2026-12-17 (triage of the candidates): tested twice without a render (wider hue jitter on versions 3.2 and 3.5, [[projects/drone/findings/finding-170-wide-hue-jitter-did-not-improve|finding 170]]: no clear gain), and on the real photos the hue shows no effect on misses while the brightness does (finding 227). Version 3.7 leaves it out. Proposed for dropping at the evaluation of the candidates, with C25 and row 7 carrying the cloth.

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: idea).
- 2026-12-10: trained at hue 0.03 and 0.06 ([[projects/drone/findings/finding-095-wider-hue-jitter-in-training-gives|finding 95]]): a small gain at matched wrong accepts; the version 3.5 pilot is trained at the default and at 0.06.
- 2026-12-12 — Reused those v3.5 checkpoints to score the 202 reviewed reference crops across all five seeds. The default setting remains the control.
- 2026-12-15: measured on the real reviewed crops: the cloth's hue matches the renders within 4 degrees, but the rendered cloth is a third darker and flatter ([[projects/drone/findings/finding-200-in-the-real-crops-the-shirts|finding 200]]).
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-18, 03:04: the owner approved data version 3.7 ("Approve version 3.7"); this one is dropped: tried twice with no gain.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-080-the-simulated-drone-camera-is-not|finding 80]]
