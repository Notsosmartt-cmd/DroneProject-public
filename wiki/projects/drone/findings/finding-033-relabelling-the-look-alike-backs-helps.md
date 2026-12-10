---
title: >-
  Finding 33: Relabelling the look-alike backs helps on crops, does not fix the real backs, and brings wrong locks on the video test
category: projects
tags: [drone, finding, audit]
node: finding
id: 33
number: 33
status: recorded
when: 17:07-17:59
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Relabelling the look-alike backs helps on crops, does not fix the real backs, and brings wrong locks on the video test
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 33: Relabelling the look-alike backs helps on crops, does not fix the real backs, and brings wrong locks on the video test

*Section of the audit: G. Label rule and real back views (added from 16:59 the same day).*

## What was found

**Relabelling the look-alike backs helps on crops, does not fix the real backs, and brings wrong locks on the video test** (17:07-17:59). A recipe (`sim/shirt_render/recipes/cls_v3.1_a_backs_ct.json`) filed the back views (heading 120 degrees or more) of the two blue long-sleeve look-alikes under "can't tell" in its training view: 365 training rows and 55 val rows moved, the pool untouched. Five trainings with the settings and seeds of the baseline trainings of finding 21, scored the same way, threshold from the pool's own val labels:

| | Baseline, five seeds | Relabelled, five seeds | In how many seeds |
|---|---|---|---|
| Real backs called "not target" (of 69) | 23, 23, 29, 37, 41 (mean 31) | 21, 24, 27, 25, 26 (mean 25) | lower in 4 of 5 |
| Real backs accepted | 52.2% mean | 50.4% mean | higher in 2, lower in 3 |
| Real crops accepted, all 253 | 80.6% | 81.8% | higher in 3, lower in 2 |
| Test: target backs called "not target" (of 90) | 22 mean | 14 mean | lower in 5 of 5 |
| Test: targets found | 89.1% | 84.1% | lower in 5 of 5 |
| Test: not-target and can't-tell crops called target (limit 2%) | 4.4% | 3.1% | lower in 4 of 5 |
| Test: can't-tell crops called target | 13.8% | 8.9% | lower in 3 of 5 |
| Test: navy backs accepted (22 crops) | 6.3% | 1.8% | lower in 4 of 5 |
| Test: look-alike backs, evidence per frame | -2.54 | -0.77 | weaker in 5 of 5 |
| Threshold picked on val | 0.07-0.29 | 0.03-0.32 | no steadier |

The rule is part of the problem on renders: with it changed, a third fewer rendered target backs are called "not target", in every seed, and the worst seeds on real backs come back into line. It costs 5 points of targets found, and a look-alike seen from behind now counts only weakly against a track. About 25 of 69 real backs are still called "not target", so the main cause on real footage is something else (finding 34). The heading rule is a stand-in: the renders do not record whether a print could have been read on other people.
- **On the video test** (ten runs with the detector at 1280 px, 17:14-17:59): under the video test's own lock rule both sets pass 5 of 5 in every seed. Under the node's rule (evidence cap and frame weight, finding 4) the baseline passes 4 of 5 in every seed and fails the back-view mark each time: its worst clip holds 0-50% of the back-view time (mean 21.8%). The relabelled models stay locked longer (92.3% of the target's visible time against 88.3%; worst back hold 34.4%), but they lock in the look-alikes-only clip in 2 of 5 seeds and make wrong locks in 3 of 5 (up to 4.07 s), where the baseline makes none. With look-alike backs no longer counting against a track, a look-alike can gather enough evidence to be locked. **As tested, the change is not safe to adopt.** A rule that asks whether a print could have been read (not the heading stand-in) has to pass the no-wrong-lock marks under the node's rule before it goes into a data version.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 33 | Look-alike backs relabelled "can't tell" in a recipe view, five seeds against the five baseline seeds | real backs "not target" 31 to 25 of 69 (means; ranges 23-41 and 21-27); test target backs "not target" 22 to 14 of 90; targets found 89.1 to 84.1%; safety number 4.4 to 3.1% | trainings 17:07-17:14; scored 17:14:40 | `relabel_backs.txt` | recipe `sim/shirt_render/recipes/cls_v3.1_a_backs_ct.json`; `docs/DATA_POOLS.md` rule 5 |
| 33 | The same ten models on video test set 1 (detector at 1280 px), replayed with the node's lock rule | baseline 4 of 5 marks in every seed, worst back hold 21.8% mean, no wrong locks; relabelled 3.4 of 5 mean, worst back hold 34.4%, a lock in the look-alikes-only clip in 2 of 5 seeds, wrong locks in 3 of 5 | runs 17:14-17:59; table 17:59:45 | `relabel_video.txt` | pass marks in `docs/VIDEO_TEST_PLAN.md`; `node/src/vision/lock.cpp` |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
