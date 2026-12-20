---
title: >-
  Finding 274: The waiting data candidates counted again on version 3.7: sun, far fronts, the plain cloth and half-hidden wearers are closed; snow, the other print and small backs are not
category: projects
tags: [drone, finding, audit]
node: finding
id: 274
number: 274
status: recorded
sources:
  - "conversation"
created: 2026-12-20T16:37:52Z
updated: 2026-12-20T16:37:52Z
summary: >-
  On 6,890 rendered test crops at equal strictness version 3.7 shows no gap any more for sun (94 against 94%), far front views (99%), half-hidden wearers (97%) and the same cloth without the print (1.5% let in); left are the look-alike in another print (12.5%, over half of all strangers let in), snowfall (5.1 against 2.0%) and the wearer's back under 200 px (60 to 80% against 95%)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# Finding 274: The waiting data candidates counted again on version 3.7: sun, far fronts, the plain cloth and half-hidden wearers are closed; snow, the other print and small backs are not

*2026-12-20, 11:20 to 11:25. The owner: "evaluate the current open items for the next data version." Nine candidates have waited since versions 3.2 to 3.5 and were never counted on a later version. Saved answers only, no model was run: `tools/audit/open_candidates_check.py`.*

## What was found

The fixed rendered tests and the two module tests pooled: 6,890 crops, the wearer labelled target 1,235, strangers 5,291. Averaged models at 192 px, each at the cut-off that lets 2% of these strangers through, so the versions stand at equal strictness. Version 3.2's model never saw the generators of the module tests; versions 3.6 and 3.7 were trained on stills of the same generators from other places.

| Candidate | Slice (crops) | 3.2 | 3.6 | 3.7 | Reading |
|---|---|---|---|---|---|
| [[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]] sun | wearer found in sun (332) / overcast (561) | 77 / 80% | 94 / 93% | **94 / 94%** | **closed** |
| [[projects/drone/problems/C11-far-front-views-in-the-follow-called|C11]] far fronts | front views over 15 m (173) | 94% | 99% | **99%** | **closed** |
| [[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]] half hidden | wearer under half visible (39) / 90% and more (986) | 82 / 78% | 94 / 94% | **97 / 94%** | closed on rendered crops; the real ones hidden by an object stay at 67 against 80% ([[projects/drone/findings/finding-261-what-version-3-7-still-misses-on|finding 261]]) |
| [[projects/drone/problems/C15-the-same-cloth-without-the-print-is|C15]] plain cloth | the same cloth without the print let in (1,083) | 1.1% | 1.4% | **1.5%** | **closed:** under the 2% of all strangers |
| [[projects/drone/problems/C12-camera-noise-above-the-renders-range|C12]] noise | wearer found, lowest (410) / highest third of noise (406) | 80 / 80% | 95 / 93% | 94 / 92% | 2 points, not clear |
| [[projects/drone/problems/C17-targets-among-trees-are-called-not-target|C17]] trees | Winter Forest (235) / test woodland (149) / other places (851) | 73 / 73 / 81% | 87 / 95 / 95% | **87 / 96 / 96%** | the woodland is closed; **Winter Forest is back views:** 71% of 82 there against 88% of 301 elsewhere, front and side 96% |
| [[projects/drone/problems/C18-in-snow-other-people-are-accepted-as|C18]] snow | strangers let in, snowfall (364) / clear (2,527) | 6.1 / 1.8% | 4.6 / 2.1% | **5.1 / 2.0%** | **open:** without the other-print look-alike still 3.4 against 0.8%; it is the falling snow, not the place (Winter Forest without snowfall 1.5%) |
| [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]] other print | let in (472) | 13.3% | 12.0% | **12.5%** | **open and unchanged by three versions:** 59 of the 106 strangers let in are this one look-alike; from the front 15%, the side 25%, behind 4% |

**The wearer's back on rendered crops is a matter of size.** Found by version 3.7: under 100 px 60% (71 crops), 100 to 200 px 80% (96), 200 to 550 px 95% (67), larger 95% (149). The fixed tests' back views, by which row 1 of [[projects/drone/plan/data-version-next|the next version]] was to be judged, are nearly all under 200 px (64 of 84); so their 62 and 68% ([[projects/drone/findings/finding-262-the-real-crops-by-view-and|finding 262]], point 5) measure small back views. Real back views are missed at every size (48, 54, 69% found under 150, to 400, over 400 px): [[projects/drone/findings/finding-275-at-the-follows-sizes-the-rendered|finding 275]].

## What this does not show

- Real pictures: no real photo shows snow, a look-alike in another print, or a winter wood. By the owner's rule for a row (a gap counted on the real crops) C18 and C22 do not qualify as they stand.
- Single runs: these are averaged models.
- Top answers: this is the order of answers at a cut-off, as `compare_versions.py` counts.

## Record

`python -I tools/audit/open_candidates_check.py`: `tools/audit/results/2026-12-20/open_candidates_check.txt`.

## Leads to

C11, C15 and C16 closed; C17 joined to the back views; C12, C18, C19 and C22 kept with these counts. [[projects/drone/plan/data-version-next|The next version]].
