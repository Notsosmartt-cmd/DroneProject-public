---
title: >-
  C17: Targets among trees are called not target more often
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C17
area: data-candidate
status: waiting
lane: a data version
track: software
blocked_by: "D1"
taken_into: "3.5"
verdict_for: "3.5"
sources:
  - "local: tools/audit/results/2026-12-10/slice_scores_v32_128.txt"
created: 2026-12-10T05:48:01Z
updated: 2026-12-20T16:43:46Z
summary: >-
  In the test-only Winter Forest 30% of target crops are called not target and in the test woodland 18%, against 8-13% in the open places.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C17: Targets among trees are called not target more often

**Status:** waiting for the owner's review of data version 3.7 (D1); (agreed in version 3.5, not judged; a later version, verdict 2026-12-17) · **Who:** software (an agent can close it); waits for D1 · **Area:** data candidate · **Proposed for:** the next version (proposed as an addition to 3.5)

## Candidate

More training layouts among trees: the woodland composer at its three spacings with bare, leafed and snow-covered trees, low light under the canopy, and trunks partly hiding people. The later checkpoints fly there.

## Evidence

The same scores by place: Winter Forest 64% target / 30% not target / 6% can't tell (70 crops); test woodland 62 / 18 / 20% (13); Summer Garden 79 / 8 / 13% (70); test yard 85 / 11 / 4% (69); Desert Highway 78 / 13 / 9% (65).

## Tested so far

Not yet. Version 3.2 already trains on one woodland layout (8 m spacing only: the 5 m and 3 m layouts found no camera place).

## History

- Opened 2026-12-10 from the review of the trained classifier's test answers and the simulation rounds (finding 85).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).
- 2026-12-17, verdict for the versions it went into (triage of the candidates, the owner: "Triage and add check"): **Not judged; a later version.** Agreed in version 3.5; its per-change test did not take the woodland out alone, and 3.6 and 3.6.2 do not weight it. Out of [[projects/drone/plan/data-version-3-7|3.7]]: a rendered fault with no sign on the real photos, which hold no trees around the wearer. Waits for a version made for the checkpoints among trees.
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-20, counted again on version 3.7 ([[projects/drone/findings/finding-274-the-waiting-data-candidates-counted-again|finding 274]]): kept, as back views: the test woodland is closed (96%); in Winter Forest front and side views are found in 96%, back views in 71% of 82 against 88% of 301 elsewhere.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it would join: [[projects/drone/plan/data-version-3-5|data version 3.5]]
