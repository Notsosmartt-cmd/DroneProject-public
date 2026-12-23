---
title: >-
  C16: Targets in direct sun are called not target twice as often
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C16
area: data-candidate
status: done
lane: a data version
track: software
blocked_by: "D1"
taken_into: "3.5, 3.6, 3.7"
verdict_for: "3.5, 3.6, 3.7"
sources:
  - "local: tools/audit/results/2026-12-10/slice_scores_v32_128.txt"
created: 2026-12-10T05:48:01Z
updated: 2026-12-20T16:43:47Z
summary: >-
  In direct sun 26% of target crops are called not target, against 12-13% in overcast and low sun.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C16: Targets in direct sun are called not target twice as often

**Status:** in data version 3.7 (2026-12-18): rendered with the brighter cloth, not tested apart ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]); (in versions 3.5 and 3.6, not judged; inside 3.7 row 7, verdict 2026-12-17) · **Who:** software (an agent can close it); waits for D1 · **Area:** data candidate · **Proposed for:** the next version (proposed as an addition to 3.5)

## Candidate

More stills in direct sun with the hard shadows and bright patches it puts on the shirt, and a check of how the exposure treats a sunlit shirt.

## Evidence

Version 3.2's 128 px classifier, five seeds, test crops of version 3.2 and the version 3.3 pilot (`tools/audit/slice_scores.py`): targets in sun 65% target / 26% not target / 9% can't tell (73 crops); overcast 80 / 12 / 9% (146); low sun 79 / 13 / 8% (83). Dawn and dusk: 68 / 24 / 8% on 24 crops.

## Tested so far

Not yet. First look at a sheet of the sunlit target crops called not target, to see whether it is shadow, burnt-out white print or colour.

## History

- Opened 2026-12-10 from the review of the trained classifier's test answers and the simulation rounds (finding 85).
- 2026-12-10: in version 3.5, agreed by the owner (version 3.5 with every row except row 6 (C10), and the torso-crop pool (C21)).
- 2026-12-17 ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]): the real photos agree: the brightest third of the real cloth is found least. Into row 7 of [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]].
- 2026-12-17, verdict for the versions it went into (triage of the candidates, the owner: "Triage and add check"): **Not judged; kept inside [[projects/drone/plan/data-version-3-7|3.7]] row 7.** The sun weights went into versions 3.5 and 3.6 and out again in 3.6.2 (light and weather as in 3.2). Its own mark (targets in sun called not target within 3 points of overcast) was never read on 3.5 or 3.6. On the real photos the brightest cloth is missed most ([[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]]); row 7 takes that up with brighter cloth and sun.
- 2026-12-17, 11:18: training test T7 ([[projects/drone/findings/finding-232-brighter-shirt-in-training-lifts-the|finding 232]]): brighter cloth lifts the brightest real third (62 to 67%); darker whole pictures make the darkest real third worse (57 to 53%).
- 2026-12-17, 12:55: status waiting for the owner's review of data version 3.7 (D1): everything an agent can do on the stills there are is done (findings 224 to 235).
- 2026-12-18, 03:04: the owner approved data version 3.7 ("Approve version 3.7"); this is its row 7.
- 2026-12-20, counted again on version 3.7 ([[projects/drone/findings/finding-274-the-waiting-data-candidates-counted-again|finding 274]]): **closed on rendered crops:** the wearer in sun is found in 94% of 332 test crops, overcast 94% of 561 (version 3.2: 77 and 80%). On the real photos the brightest third of the cloth is no longer missed more ([[projects/drone/findings/finding-261-what-version-3-7-still-misses-on|finding 261]]).

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the bundle it would join: [[projects/drone/plan/data-version-3-5|data version 3.5]]
- 2026-12-19, verdict for version 3.7: **kept:** rendered with the brighter cloth, not tested apart; next step a count by sun on the tests there are ([[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]]). Next: [[projects/drone/plan/data-version-next|the next version, proposed]].
- 2026-12-21: real evidence of the near case: a wearer backlit by a low sun scored 0.0 in flight 45 and was lost for 12.8 s ([[projects/drone/findings/finding-289-at-4-m-the-drone-held|finding 289]], L23).
