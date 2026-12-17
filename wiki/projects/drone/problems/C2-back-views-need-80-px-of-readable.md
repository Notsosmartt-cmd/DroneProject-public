---
title: >-
  C2: Back views need 80 px of readable print for a firm label
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C2
area: data-candidate
status: dropped
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-070-from-behind-the-label-rule-calls]]"
    type: derived_from
track: software
blocked_by: ""
taken_into: "3.5, 3.6"
verdict_for: "3.5, 3.6"
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-17T15:29:19Z
summary: >-
  Back views need 80 px of readable print for a firm label (back_min_print_128, from 120 degrees)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C2: Back views need 80 px of readable print for a firm label

**Status:** dropped (version 3.5's 80 px rule hurt; replaced by 30 px in 3.6; verdict 2026-12-17) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** next version · **Who:** software (an agent can close it); waits for D1

## Candidate

Back views need 80 px of readable print for a firm label (`back_min_print_128`, from 120 degrees)

## Evidence

Found 2026-12-09 16:20. finding 70

## Tested so far

relabel recipe `cls_v3.2_a_backs80` on version 3.2: target backs called "not target" 19 to 12; worst back-view lock share 0-41% to 47-83% on the video test
- 2026-12-17 ([[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]): how back views are labelled moved the real-photo score more than anything else, three times (version 3.5's pilot 48.5% with the 80 px rule, 64.2% without; version 3.6's pilot 60.7%, 54.4% with the wearer's backs 'can't tell'). In version 3.6's plain stills the wearer is never seen from behind, and look-alikes from behind are 'not target' three times as often as in version 3.2. Carried on in [[projects/drone/problems/C29-the-plain-stills-never-show-the-wearer|C29]] (one rule for every back view, 30 px) and in T6a of [[projects/drone/plan/training-tests|the training tests]].

## Plan

Row 2 of version 3.6. **Needs:** the version's folder (step 1 of [[projects/drone/plan/data-version-3-6-build|the build order of version 3.6]]). **Unblocks:** rows 3, 4, 8 and 9, which use this label rule.

**Change:** version 3.6's `pool.json`; `sim/shirt_render/prepare_v3.py` (two options, below); one recipe.
**Leave alone:** `label_of` itself and every older pool's rule.

**Steps**

1. In the new `pool.json`, copy version 3.5's `label_rule` and set `back_min_print_128` to 30 (it was 80); keep `back_from_deg` 120. That is the whole rule: from behind, 30 px of readable print or more is firm for the wearer and the look-alikes alike, less is "can't tell", with no band between. No code change.
2. Give `prepare_v3.py` the options `--rule FILE` and `--out FOLDER`, so the same stills can be prepared twice without one run deleting the other's crops.
3. **Control A, the wearer's backs only:** a recipe with a `relabel` rule that puts other people's backs of 30 to 80 px back to "can't tell". Model it on `sim/shirt_render/recipes/cls_v3.5_pilot1_nobackrule.json`.
4. **Control B, the older margin:** a rule file without the two back keys, prepared into a folder of its own; the 24 to 36 px band then applies to backs as well.

*Check before training:* run the new rule on version 3.5's pilot into a scratch folder. It must give finding 171's counts: 68 crops to target and 105 to not target in the training split.

**If it fails:** if control A beats the main rule, use A and say so in the manifest; the main rule's extra "not target" backs are then the suspect.

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: ready (label rule key)).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).
- 2026-12-15: build plan written at the owner's request, from the code as it stood that day. Nothing built yet.
- 2026-12-15: version 3.6 approved by the owner, with this in it.
- 2026-12-17, verdict for the versions it went into (triage of the candidates, the owner: "Triage and add check"): **Dropped.** Version 3.5's 80 px rule is what hurt its pilot (finding 118: taken out, the wearer's backs on the reference clips 16% to 41%, the area under the curve up on every test). Version 3.6 replaced it with 30 px for the wearer and other people alike, kept in 3.6.2, whose back job met its mark (+11.7 on its own part, 1 to 23; real photos +1.3). How back views are labelled carries on in [[projects/drone/problems/C29-the-plain-stills-never-show-the-wearer|C29]] ([[projects/drone/plan/data-version-3-7|3.7]] row 1).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-070-from-behind-the-label-rule-calls|finding 70]]
