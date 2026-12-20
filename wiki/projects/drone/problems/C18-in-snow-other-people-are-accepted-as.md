---
title: >-
  C18: In snow other people are accepted as the target more often
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C18
area: data-candidate
status: waiting
lane: a data version
track: software
blocked_by: "D1"
taken_into: "3.5, 3.6"
verdict_for: "3.5, 3.6"
sources:
  - "local: tools/audit/results/2026-12-10/slice_scores_v32_128.txt"
created: 2026-12-10T05:48:01Z
updated: 2026-12-20T16:43:46Z
summary: >-
  In snow 6.9% of not-target crops are called target, against 0.4-2.0% in every other weather.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C18: In snow other people are accepted as the target more often

**Status:** waiting for the owner's review of data version 3.7 (D1); (in versions 3.5 and 3.6, no effect shown; a later version, verdict 2026-12-17) · **Who:** software (an agent can close it); waits for D1 · **Area:** data candidate · **Proposed for:** the next version (proposed as an addition to 3.5)

## Candidate

More not-target people in snow, and a look at whether falling flakes over a plain blue top read as the white print.

## Evidence

The same scores by weather, not-target crops called target: snow 6.9% (70 crops); clear 1.9% (520); high sun 2.0%; fog 1.7%; haze 1.6%; rain 1.0%; dawn and dusk 0.4%.

## Tested so far

Not yet. A sheet of the wrongly accepted snow crops first.

## History

- Opened 2026-12-10 from the review of the trained classifier's test answers and the simulation rounds (finding 85).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).
- 2026-12-17, verdict for the versions it went into (triage of the candidates, the owner: "Triage and add check"): **No effect shown; a later version.** More strangers in snow made no difference on the still tests in version 3.5 (finding 118, row 11); the weights stayed in 3.6 and are gone from 3.6.2. Its mark (wrong accepts in snow under 3%) was not read. Out of [[projects/drone/plan/data-version-3-7|3.7]]: there are no real pictures in snow.
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-20, counted again on version 3.7 ([[projects/drone/findings/finding-274-the-waiting-data-candidates-counted-again|finding 274]]): kept: in falling snow 5.1% of 364 strangers are let in against 2.0% in clear weather, 3.4 against 0.8% without the look-alike in another print; Winter Forest without snowfall 1.5%. No real photo shows snow, so no real gap is counted.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it would join: [[projects/drone/plan/data-version-3-5|data version 3.5]]
