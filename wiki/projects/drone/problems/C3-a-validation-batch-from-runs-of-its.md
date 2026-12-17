---
title: >-
  C3: A validation batch from runs of its own with every pilot and full batch
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C3
area: data-candidate
status: done
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-069-version-3-3s-pilot-does-not-beat]]"
    type: derived_from
track: software
blocked_by: ""
taken_into: "3.5, 3.6"
verdict_for: "3.5, 3.6"
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-17T17:53:44Z
summary: >-
  A validation batch from runs of its own with every pilot and full batch
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C3: A validation batch from runs of its own with every pilot and full batch

**Status:** done (verdict 2026-12-17) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** next version · **Who:** software (an agent can close it); waits for D1

## Candidate

A validation batch from runs of its own with every pilot and full batch

## Evidence

Found 2026-12-09 15:20. finding 69: thresholds picked on 25-48 validation targets decide most score differences

## Tested so far

the `val` size in `batch_sizes.py`
- 2026-12-17 ([[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]], [[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]): the cut-off taken from rendered validation crops runs from 0.13 to 0.89 over 44 models and lets through 0.5 to 7.0% of the real strangers; with half the validation crops from the trained version's own generator it lands low. Proposed instead (row A3 of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]], test T5 of [[projects/drone/plan/training-tests|the training tests]]): stop, pick and cut off on versions left out of training.

## Plan

Row 4 of version 3.6. **Needs:** rows 2 and 3's options.

**Change:** `sim/shirt_render/batch_sizes.py` (the `val` size's options for this version), `tools/audit/validation_operating_point.py` (only if it cannot take the new batch by name).
**Leave alone:** `val1` of version 3.5; every test set.

**Steps**

1. Render `val1` of version 3.6 with `--split-all val`, the lead weights of row 3 in equal thirds (wearer, other print, plain cloth) and a near share set from the calibration batch's yield. For scale: version 3.5's `val1` gave 9 firm wearer crops at 2-4 m out of 91 near sightings, under the 80 px rule that row 2 replaces.
2. Count. *Check:* 60 wearer, 60 other-print and 60 plain-cloth crops, all firm and at 2-4 m, from at least 8 scenes; no scene with more than a fifth of any group.
3. Pick the cut-off on this batch alone at 2% wrong accepts, as finding 173 did, for each of the five seeds.
4. Leave one scene out at a time and pick it again. *Check:* no scene moves it by more than 0.05 (one moved it by 0.19 before).
5. Only then score the two tests once, with the targets found beside the wrong accepts.

**If it fails:** the spread between seeds is over 0.05 although the counts are met: the batch is not the cause. Say so, and report the cut-off as a range.

Order and commands: [[projects/drone/plan/data-version-3-6-build|the build order of version 3.6]].

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: ready).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).
- 2026-12-15: build plan written at the owner's request, from the code as it stood that day. Nothing built yet.
- 2026-12-15: version 3.6 approved by the owner, with this in it.
- 2026-12-17, verdict for the versions it went into (triage of the candidates, the owner: "Triage and add check"): **Kept, as [[projects/drone/plan/data-version-3-7|3.7]] row A3.** Version 3.5's own batch held 14 targets, too few; version 3.6's 160 (38 at 2 to 4 m of 60 wanted); 3.6.2 uses one validation set of 208 targets for every recipe, so cut-offs can be compared. What it was for is not reached: the cut-off still moves with the training data (0.78 with version 3.2's stills, 0.24 with 3.6's plain stills added, on the same validation set, [[projects/drone/findings/finding-231-version-3-6s-plain-stills-make-real|finding 231]]), and validating on other versions' 182 targets was worse (training test T5).
- 2026-12-17, 12:55, closed (the owner: "finish whatever is open for the shirt recognizer"): **done.** Version 3.6.2 made one validation set the standard for every recipe (208 targets), so cut-offs and stopping points compare. Picking the cut-off on generators never trained on instead (182 targets) changes nothing on the real photos (5.4% of real strangers through against 5.1%, averaged) and stopping on them was worse (training test T5, [[projects/drone/findings/finding-231-version-3-6s-plain-stills-make-real|finding 231]]); [[projects/drone/findings/finding-234-no-rendered-source-gives-a-cut|finding 234]]. No further validation batch is asked of version 3.7.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-069-version-3-3s-pilot-does-not-beat|finding 69]]
