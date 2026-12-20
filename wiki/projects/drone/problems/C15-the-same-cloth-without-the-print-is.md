---
title: >-
  C15: The same cloth without the print is accepted too often
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C15
area: data-candidate
taken_into: "3.7"
verdict_for: "3.7"
status: done
lane: a data version
relationships:
  - target: "[[projects/drone/findings/finding-054-version-3-2-beats-version-3-1-on]]"
    type: derived_from
  - target: "[[projects/drone/findings/finding-059-at-192-px-version-3-2-is]]"
    type: derived_from
track: software
blocked_by: "D1"
sources:
  - "local: docs/DATA_POOLS.md (candidate table, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-20T16:43:47Z
summary: >-
  The same cloth without the print accepted too often (12.2% against version 3.1's 5.1%; 11.2% at 192 px with a seed spread of 0.8-17.9%)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C15: The same cloth without the print is accepted too often

**Status:** in data version 3.7 (2026-12-18): rendered with change 3, not tested apart ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]); (in version 3.5, agreed 2026-12-10) · **Area:** data candidate (fixed in the stills or the training recipe) · **Proposed for:** next version, after candidate 3 · **Who:** software (an agent can close it); waits for D1

## Candidate

The same cloth without the print accepted too often (12.2% against version 3.1's 5.1%; 11.2% at 192 px with a seed spread of 0.8-17.9%)

## Evidence

Found 2026-12-09 (findings 54, 59). the spread follows a threshold picked on 48 validation targets, so candidate 3 comes first

## Tested so far

not yet: after a validation batch exists, count these look-alikes by view and distance and add them where they are accepted
- 2026-12-17 ([[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]]): on the real photos version 3.6's model lets in blue-topped strangers less often than version 3.2's (1.6% against 5.8% at equal strictness) and dark-topped ones more (2.3% against 1.4%). Real blue tops are 3% of the strangers; in the renders 30 to 42% ([[projects/drone/problems/C28-other-people-in-the-stills-wear-blue|C28]]).

## History

- 2026-12-10: where it is accepted, measured (`tools/audit/slice_scores.py`, top answer): side views under 120 px 14.9% (39 crops); side views of 120 px and more 3.7%; fronts and backs 0-2.4%. So the candidate is small side views of the same cloth without the print.
- Entered 2026-12-09 from the candidate table of `docs/DATA_POOLS.md` (state then: idea).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).
- 2026-12-17 (triage of the candidates): agreed in version 3.5 (row 7) but never built; 3.5's pilot rendered without it and 3.6 did not take it up, so it has no version to give a verdict for. What it is after, the plain cloth taken for the wearer, is close to [[projects/drone/problems/C28-other-people-in-the-stills-wear-blue|C28]] (strangers' tops, 3.7 row 4); weigh the two together.
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-18, 03:04: the owner approved data version 3.7 ("Approve version 3.7"); this is its row 4 (weighed with C28).
- 2026-12-20, counted again on version 3.7 ([[projects/drone/findings/finding-274-the-waiting-data-candidates-counted-again|finding 274]]): **closed:** the same cloth without the print is let in on 1.5% of 1,083 rendered test crops by version 3.7, under the 2% of all strangers.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it waits in: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- Evidence: [[projects/drone/findings/finding-054-version-3-2-beats-version-3-1-on|finding 54]], [[projects/drone/findings/finding-059-at-192-px-version-3-2-is|finding 59]]
- 2026-12-19, verdict for version 3.7: **kept for the next version:** rendered with change 3, not tested apart; the new torso classifier takes the same cloth without the print for the shirt on 2.0% of rendered strangers against 3.5% ([[projects/drone/findings/finding-248-the-torso-classifier-trained-on-version|finding 248]]). Next: [[projects/drone/plan/data-version-next|the next version, proposed]].
