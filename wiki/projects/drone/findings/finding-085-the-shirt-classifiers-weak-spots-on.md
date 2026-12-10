---
title: >-
  Finding 85: The shirt classifier's weak spots on the rendered test crops are small people, direct sun, trees, body states and two look-alikes; almost no test target is cut by the frame
category: projects
tags: [drone, finding, audit]
node: finding
id: 85
number: 85
status: recorded
when: 2026-12-10 00:40-01:05
sources:
  - "local: tools/audit/results/2026-12-10/slice_scores_v32_128.txt"
  - "local: tools/audit/results/2026-12-10/slice_scores_v33pilot_192.txt"
  - "local: tools/audit/slice_scores.py"
created: 2026-12-10T05:58:57Z
updated: 2026-12-10T06:53:44Z
summary: >-
  Two classifiers on the test crops, sliced: targets are missed most when small (30-36% under 60 px), in direct sun (26-29%), among trees (30-35% in the Winter Forest) and in a crouch, sit, kneel or bend (31%); the same cloth with another print is accepted on 6.8% and 28.8%, small side views of the plain cloth on 15%, snow 7-9%. No test target is cut by the frame.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 85: The shirt classifier's weak spots on the rendered test crops are small people, direct sun, trees, body states and two look-alikes; almost no test target is cut by the frame

*A review of the trained classifiers and the simulation rounds, 2026-12-10 00:40-01:05. Version 3.2's 128 px classifier (the one the simulated flights use) and the version 3.3 pilot's 192 px classifier, five seeds each, top answer, on the test crops of version 3.2 batch `a` and the version 3.3 pilot: 302 target, 1,006 not target, 450 can't tell.*

## What was found

Version 3.2's classifier over all test crops labelled target: called target 76%, not target 15%, can't tell 9%. Not-target crops called target: 2.0%.

**Where targets are missed** (target / not target / can't tell):

| Slice | Crops | Version 3.2's classifier, 128 px | The version 3.3 pilot's, 192 px | Compare with (version 3.2's) |
|---|---|---|---|---|
| Person box under 60 px a side | 14 | 63% / 36% / 1% | 70% / 30% / 0% | 170-250 px: 87% / 4% / 9% |
| Person box 60-120 px | 160 | 68-73% / 19% / 8-13% | 63-71% / 24-26% / 6-10% | |
| Direct sun | 73 | 65% / 26% / 9% | 68% / 29% / 3% | overcast 80% / 12% / 9%; low sun 79% / 13% / 8% |
| Winter Forest (test only) | 70 | 64% / 30% / 6% | 63% / 35% / 2% | Summer Garden 79% / 8% / 13%; test yard 85% / 11% / 4% |
| Test woodland | 13 | 62% / 18% / 20% | 63% / 25% / 12% | |
| Crouch, sit, kneel or bend | 18 | 59% / 31% / 10% | 61% / 31% / 8% | upright 77% / 14% / 9% |
| Dawn and dusk | 24 | 68% / 24% / 8% | | clear 75% / 17% / 8% |

Blur up to 4 px, noise up to 10 levels, JPEG quality down to under 50, loss of contrast, fog and haze made no clear difference (called target within 5 points of the average). Worn things neither (a cap or beanie 80% on 21 crops; a backpack, handbag or strap 75% on 24). Other people in the crop: no steady pattern (60% and 91% in two groups of 16 and 17 crops).

**Where other people are accepted** (not-target crops called target):

| Slice | Crops | Version 3.2's classifier | The version 3.3 pilot's | Compare with (version 3.2's) |
|---|---|---|---|---|
| The same cloth with another white print | 77 | 6.8% | 28.8% | other colours 0.4% |
| The same cloth without the print | 174 | 4.7% | 3.0% | |
| ... seen from the side, under 120 px | 39 | 14.9% | 7.7% | from the side at 120 px and more 3.7%; fronts and backs 0-2.4% |
| Snow | 70 | 6.9% | 8.9% | every other weather 0.4-2.0% |
| 18 m and farther | 316 | 4.7% | | 12-18 m 0.4% |
| Summer Garden | 225 | 3.6% | | the other places 1.1-2.3% |

The pilot's classifier was trained on the pilot alone (54 crops of the other-print look-alike against 111 in version 3.2), so its 28.8% is partly the pilot's size.

**What the test cannot judge:**

- Only 11 of 302 test targets are under half visible and none is cut by the frame. In the follow at 2.5 m behind the frame cut the feet on 6-26% of frames and the head on 4-16% (rounds R004 to R007).
- Body states: 18 test targets in all (3 to 7 of each state), too few to judge a state on its own.

**Size matters most, and the close follow has size to spare.** A person 2.5 m away is about 570 px tall through the profile camera, and the classifier is given the whole person shrunk to 128 px. A crop of the upper body alone would give the print 5.3 times the pixels. Counted from the crop indexes: of 68 back views of the wearer over 200 px in the picture, 1 carries 80 px of readable print now and 44 would with an upper-body crop (candidate C21 has the table).

## Record

- Scored 2026-12-10 00:40-01:05 with `tools/audit/slice_scores.py` (`python -I tools/audit/slice_scores.py <scoreboard name> <size> <out>`); weights `sim/shirt_render/runs/audit/scoreboard/cls_v3.2_a_128/seed1..5` and `cls_v3.3_pilot1_192/seed1..5`.
- Saved output: `tools/audit/results/2026-12-10/slice_scores_v32_128.txt`, `slice_scores_v33pilot_192.txt`.
- Limits: slices of 11-80 crops move by several points between seeds; the Winter Forest and the two test layouts are test-only places, so part of their gap is the place being new; the sun, tree and snow slices overlap (Winter Forest holds the snow stills). No model was trained for this finding. A first pass of the slice dropped groups under 8 crops and read the test as holding no body states or worn things; corrected at 01:00.

## Leads to

New data candidates: [[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]] (sun), [[projects/drone/problems/C17-targets-among-trees-are-called-not-target|C17]] (trees), [[projects/drone/problems/C18-in-snow-other-people-are-accepted-as|C18]] (snow), [[projects/drone/problems/C19-people-cut-by-the-frame-or-half|C19]] (people cut by the frame), [[projects/drone/problems/C20-the-test-crops-hold-no-target-with|C20]] (body states), [[projects/drone/problems/C21-the-classifier-throws-away-the-close-view|C21]] (a torso crop at full size), [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]] (other prints); [[projects/drone/problems/C15-the-same-cloth-without-the-print-is|C15]] narrowed to small side views. Proposed as rows 9 to 14 of [[projects/drone/plan/data-version-3-5|data version 3.5]].

## Links

- Index: [[projects/drone/findings/findings|all findings]]
