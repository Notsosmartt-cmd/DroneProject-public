---
title: >-
  C20: Targets crouching, sitting, kneeling or bending are missed twice as often, and the test holds only 18 of them
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C20
area: data-candidate
status: done
lane: a data version
track: software
blocked_by: ""
taken_into: "3.5, 3.6"
verdict_for: "3.5, 3.6"
sources:
  - "local: tools/audit/results/2026-12-10/slice_scores_v32_128.txt"
created: 2026-12-10T05:48:01Z
updated: 2026-12-17T15:29:20Z
summary: >-
  On the 18 test targets in a crouch, sit, kneel or bend the classifier says not target 31% of the time against 14% upright, also after training on the version 3.3 pilot; too few test crops to judge each state.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C20: Targets crouching, sitting, kneeling or bending are missed twice as often, and the test holds only 18 of them

**Status:** done (3.6.2's pose job met its mark; verdict 2026-12-17) · **Who:** software (an agent can close it); waits for D1 · **Area:** data candidate · **Proposed for:** the next version (proposed as an addition to 3.5)

## Candidate

More target stills in a crouch, a sit, a kneel and a bend (version 3.3's pilot holds 45 such target crops for training), and test-only stills and video clips (set 2) with at least 30 target crops of each state, so the result can be judged.

## Evidence

The test crops of version 3.2 and the version 3.3 pilot (`tools/audit/slice_scores.py`, top answer over five seeds). Targets in a crouch, sit, kneel or bend (18 crops: 3 to 7 of each): version 3.2's classifier, which never saw them, calls them target 59% / not target 31% / can't tell 10%, against 77% / 14% / 9% upright. The pilot's own classifier, trained on 45 such target crops: 61% / 31% / 8% against 78% / 17% / 4%. Worn things made no difference on what there is to judge (a cap or beanie: 80% target on 21 crops; a backpack, handbag or strap: 75% on 24; nothing worn 76%).

## Tested so far

The slices above. Goes with [[projects/drone/problems/C6-a-second-video-test-set-with-the|C6]] (the second video test set).
- 2026-12-17 ([[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]): version 3.6's pose stills (bent, sitting, things worn) gave 58.2% on the real photos, against 60.8% for the same number of plain stills, with the widest spread between runs of all (44 to 67). No more of them in [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]]; the real photos hold too few such crops to say where they miss.

## History

- Opened 2026-12-10 from the review of the trained classifier's test answers (finding 85). Corrected the same day: the first slice dropped groups under 8 crops and so read the test as holding none of these; it holds 18.
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).
- 2026-12-17, verdict for the versions it went into (triage of the candidates, the owner: "Triage and add check"): **Done.** Body states went in with version 3.5 (no difference on the still tests) and became 3.6.2's pose job: its own part +11.0 (4 to 20), mark met; the real photos −2.6, not shown either way. The pose stills stay in the base; [[projects/drone/plan/data-version-3-7|3.7]] adds no more until row 8's tests.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it would join: [[projects/drone/plan/data-version-3-5|data version 3.5]]
