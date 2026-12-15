---
title: >-
  What data version 3.6 is expected to gain
category: projects
tags: [drone, plan, data]
node: plan
id: data-version-3-6-expected
status: current
sources:
  - "data/real-footage-review-2026-12-15/cover_effect.txt"
created: 2026-12-15T21:30:00Z
updated: 2026-12-15T21:30:00Z
summary: >-
  For each row of the version 3.6 proposal: the figure now, the mark to pass and how sure it is.
provenance:
  extracted: 0.7
  inferred: 0.25
  ambiguous: 0.05
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# What data version 3.6 is expected to gain

Part of [[projects/drone/plan/data-version-3-6|the version 3.6 proposal]]; the row numbers are that page's.

Written 2026-12-15. Rows 8 and 9 were added later the same day. Only row 2's gain has been measured; the rest are marks to pass.

| Row | Now, measured | Expected | How sure |
|---|---|---|---|
| 2 | backs accepted on the reference clips 16%; 110 target crops | about 40%; 178 | measured by recipe on version 3.5's own stills |
| 3 | look-alike accepted 62-70%; 46.5% at the strict cut-off | under 10% | the direction is measured (87% without the other prints); the size is not |
| 4 | cut-off 0.43-0.78 between seeds; 3.9% wrong accepts on the broad test | spread under 0.05; 2% or under | reasoned, not measured. The strict cut-off cost targets found (90% -> 72%), and may again |
| 6 | 0.5-7.5% of the wearer's boxes cut at a side | 5-18%, as the mounted camera gives | the count follows from the shape; the effect on scores is not measured |
| 7 | cloth brightness 27%, light-to-dark 17-19% | 32-49% and 17-34% | the look follows from the change; the effect on scores is not measured |
| 8 | beside the wearer, 3.6% of real crops wrongly accepted (7 of 194); the wearer found in 47% of real crops when covered, 53% when clear | wrong accepts at or under 2% there; targets found about the same | the direction is reasoned. The counts are small, and at most 6 points separate covered from clear, so a large gain in targets found is not expected |
| 9 | the wearer missed in 12 playground frames; targets found 52% behind an object, 53% clear | fewer people missed by the detector; targets found about the same | the shirt model is no worse on half-hidden real crops, so the gain is for the detector, and only if the tuned detector is used: the drone flies the stock one |
| The whole version | version 3.5's pilot: area under the curve 0.88-0.91; targets found at 5% wrong 65% | at least version 3.3's pilot (0.94-0.96; 78%), with the look-alike under 10% (version 3.3's pilot: 31%) | a mark, not a forecast: no single change explained the whole gap to version 3.3 ([[projects/drone/findings/finding-118-version-3-5s-back-view-rule-is|finding 118]]) |

**Where the evaluation stands.** Version 3.5's pilot was rendered, trained and scored, and lost to version 3.3's pilot ([[projects/drone/findings/finding-106-version-3-5s-pilot-loses-targets-to|finding 106]]); the cause was its back-view rule ([[projects/drone/findings/finding-118-version-3-5s-back-view-rule-is|finding 118]]), which row 2 replaces. Since then everything that can be judged without a render has been ([[projects/drone/findings/finding-167-the-version-3-5-scoreboard-used-155|finding 167]], [[projects/drone/findings/finding-171-changing-the-back-view-rule-affects|finding 171]], [[projects/drone/findings/finding-172-saved-render-framing-underrepresents-the-edges|finding 172]], [[projects/drone/findings/finding-173-a-validation-only-2-percent-cap|finding 173]], [[projects/drone/findings/finding-180-the-validation-cap-leaves-the-broad|finding 180]], [[projects/drone/findings/finding-200-in-the-real-crops-the-shirts|finding 200]]). Version 3.6 itself cannot be judged until its pilot is rendered.

**Nine rows at once.** Version 3.5 bundled many changes and it took six more trainings to find the one that hurt ([[projects/drone/findings/finding-118-version-3-5s-back-view-rule-is|finding 118]]). So rows 6, 8 and 9 are tagged still by still and can each be taken out by recipe, row 2 is prepared three ways from the same stills, and a row whose paired stills fail stays out of the pilot.
