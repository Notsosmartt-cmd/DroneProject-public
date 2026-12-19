---
title: >-
  C10: A person crossing in front of the target in the crop
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C10
area: data-candidate
status: done
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-079-in-closed-loop-with-the-people]]"
    type: derived_from
track: software
blocked_by: ""
taken_into: "3.6, 3.7"
verdict_for: "3.6, 3.7"
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-19T13:43:48Z
summary: >-
  A person crossing in front of the target in the classifier's crop: a front view turns "not target"
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C10: A person crossing in front of the target in the crop

**Status:** in data version 3.7 (2026-12-18): 280 more beside stills showed no gain ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]); the stills stay in the base, no more are planned; (version 3.6 row 8, 3.6.2's beside job; kept as 3.7 row 6, verdict 2026-12-17) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** next version · **Who:** software (an agent can close it); waits for D1

## Candidate

A person crossing in front of the target in the classifier's crop: a front view turns "not target"

## Evidence

Found 2026-12-09 17:48. finding 79: 30 of 111 crossings in eight phase 6 sets had a "not target" drop while the crosser's box overlapped the target's; in 11 the lock went to another track for under 1 s

## Label rule (proposed 2026-12-15)

In place of dropping every crop in which others fill over 20% of the box. Pixels are counted in the identification mask, inside the detector's box:

1. **The wearer's crop:** kept while the wearer fills more of it than anybody else. Target at 30 px of readable print or more, else "can't tell" (the rule of version 3.6's row 2).
2. **Somebody else's crop:** kept while they fill at least twice what the wearer fills, and labelled as usual, even if some of the wearer's print shows at its edge.
3. **Anything between** (one box round both): out of training and validation; kept in the test and reported apart, as `both` is in the real pool ([[projects/drone/findings/finding-204-the-real-footage-is-labelled-4|finding 204]]).

The factor of two is a first guess; a calibration batch looked at by eye sets it. To change: `sim/shirt_render/prepare_v3.py` and `torso_cut.py` (both hold the 20% rule). Older versions keep their rule.

## Tested so far

not yet: count the training crops with a second person over the target's box
- 2026-12-17 ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]): on the real photos a wearer overlapped by somebody over 20% of the box is found as often as one who is not (68% against 67%, 243 crops). Overlap is not where the real misses are. Version 3.6's beside stills still helped on the real photos (68.0% against 60.8% for plain ones, [[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]), so row 6 of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]] adds 280 more of them, not wider kinds.

## Plan

Row 8 of version 3.6. **Needs:** row 2's rule.

**Change:** `sim/shirt_render/env_render.py` (`--beside 0.25`), `sim/shirt_render/prepare_v3.py` and `sim/shirt_render/torso_cut.py` (the label rule above).
**Leave alone:** `max_overlap` for every older version: the new rule runs only when the pool's `label_rule` has a `shared_crop` entry.

**Steps**

1. **Place the second person.** For a quarter of the wearer's stills, put one of the group 0.7 to 1.2 m from the wearer on the camera's side, shifted 0 to 0.45 m sideways (`place()` already keeps people 0.7 m apart). In a third of these the second person wears a look-alike top. Own random stream; `beside` written into the still's record.
2. **Measure who fills the crop.** In `measures()`, add the largest share of any one other person and the wearer's share. Today it only has all the others together.
3. **The rule** as one function, `shared_crop(...)`, used by both scripts: keep, or leave out of training with the reason "shared crop". Test-split crops it leaves out go to the index with that reason and are scored apart.
4. **Unit test** the function: the wearer alone; a quarter, half and most of the crop covered; somebody else with a slice of the wearer at the edge; two people filling it equally.
5. **Paired stills:** one still with the second person absent, then at a quarter, a half and most of the wearer's box, 6 sets. Two crops a set, checked by eye. This sets the factor of two.
6. *Check on the pilot:* the wearer covered over 20% of the box in 20 to 30% of their sightings (`data/real-footage-review-2026-12-15/cover_effect.py` has the measure); at least 60 crops of each kind in validation and in test.
7. Train with and without the tagged crops.

**If it fails:** targets found drops and wrong accepts beside the wearer does not: leave the crops out by recipe and keep the stills for the detector.

Order and commands: [[projects/drone/plan/data-version-3-6-build|the build order of version 3.6]].

## History

- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: idea).
- 2026-12-10: left out of version 3.5 by the owner (row 6). The lock handles crossings under the per-second rule (0 of 42 dropped, round R010).
- 2026-12-15: measured on the labelled real footage: another person covers more than 20% of the wearer's box in 179 of 794 sightings (23%), and 27 more boxes hold both. The renders drop such crops (3.8 to 5.6% of them) ([[projects/drone/findings/finding-205-in-the-real-footage-another-person|finding 205]]). Still left out by the owner's word of 2026-12-10; this is the evidence it lacked.
- 2026-12-15, later: the owner: "Add both rows". Row 8 of [[projects/drone/plan/data-version-3-6|the version 3.6 proposal]], with the label rule above. Corrected evidence: by one box measure the wearer is covered in 23% of real and 15-18% of rendered sightings; the model finds 47% of covered real targets against 53% of clear ones, so the likelier gain is in wrong accepts beside the wearer (3.6% against 0.7%) ([[projects/drone/findings/finding-205-in-the-real-footage-another-person|finding 205]]).
- 2026-12-15: build plan written at the owner's request, from the code as it stood that day. Nothing built yet.
- 2026-12-15: version 3.6 approved by the owner, with this in it.
- 2026-12-17, verdict for the versions it went into (triage of the candidates, the owner: "Triage and add check"): **Kept, as [[projects/drone/plan/data-version-3-7|3.7]] row 6.** Version 3.6's second person beside or in front of the wearer, as 3.6.2's beside job: its own test part −3.5 (−11 to 3, mark not met; it stood at 93% already), but the real photos +7.1 (1 to 14) against the same number of plain stills, one of the two jobs that raised them. On the real photos an overlapped wearer is found as often as one who is not ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]), so more is added for the strangers beside the wearer, not for the covering. Its Gazebo mark (crossings) was not run.
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-18, 03:04: the owner approved data version 3.7 ("Approve version 3.7"); this is its row 6.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-079-in-closed-loop-with-the-people|finding 79]]
- 2026-12-19, verdict for version 3.7: **done, no more of it:** 280 more beside stills gave nothing (0.0 on its own part, −1.3 on the real photos); the stills stay in the base ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]).
