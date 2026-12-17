---
title: >-
  Finding 225: More stills do not raise the real-photo score, and version 3.6's plain stills lower it
category: projects
tags: [drone, finding, audit]
node: finding
id: 225
number: 225
status: recorded
sources:
  - "conversation"
created: 2026-12-17T06:41:48Z
updated: 2026-12-17T06:41:48Z
summary: >-
  More stills do not raise the real-photo score, and version 3.6's plain stills lower it
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 225: More stills do not raise the real-photo score, and version 3.6's plain stills lower it

## What was found

*2026-12-17, finished by 01:52 (commit 54ea2a9). The owner asked whether version 3.6's loss on the real photos comes from having less to train on. Every trained model with saved answers scored one way (`tools/audit/variants_table.py`): the wearer's crops found when 2% of other people's are let through, five runs each, single runs averaged. Nothing trained.*

**1. It is not the amount.** Version 3.6's set is version 3.2's with 1,747 stills added: 936 firm crops of the wearer against 431. And on the real photos more of version 3.2's own stills stopped helping early, while the rendered score went on rising:

| Version 3.2, training stills | 211 | 422 | 844 | all 1,079 |
|---|---|---|---|---|
| Fixed rendered tests | 69% | 78% | 80% | 84% |
| Real photos | 57% | 64% | 65% | 65% |

**2. Version 3.6's plain stills lower the real score, the more of them the lower.** Each row is version 3.2's stills plus what is named:

| Added to version 3.2 | Fixed rendered tests | Real photos | Between runs |
|---|---|---|---|
| nothing | 84.4% | 65.2% | 61 to 70 |
| 47% of the plain stills (about 245) | 84.6% | 60.8% | 59 to 65 |
| all 522 plain stills | 88.3% | 57.6% | 54 to 59 |
| the close stills only (250) | 84.5% | **69.1%** | 62 to 75 |
| the beside stills only (240) | 86.0% | **68.0%** | 64 to 76 |
| the back stills only | 86.5% | 62.1% | 52 to 68 |
| the cover stills only | 82.3% | 59.0% | 53 to 65 |
| the pose stills only | 86.2% | 58.2% | 44 to 67 |
| a quarter / a half / all of the batch | 86.2 / 86.5 / 89.5% | 62.3 / 62.8 / 58.3% | |

The loss from the plain stills is even over sizes and places (real photos of 2026-12-12 at 2% of the real others: 61% to 53%; under 150 px 52 to 43, over 550 px 71 to 62). The close stills help at every size, the small ones too (under 150 px: 58% against 43% for the same number of plain stills).

**3. What is ruled out as the cause, by trainings already done:** the hard cases (the plain stills lose as much alone); the new contrast look (the half of version 3.6's pilot with it: 58.9% on the real photos, the half without: 53.4%); the tall shape (tall half 54.4%, wide half 51.8%, both at half size).

**4. What differs in the plain stills and is not tested:**

| | Version 3.2 | Version 3.6, plain stills |
|---|---|---|
| The wearer seen from behind | 279 of 803 (35%) | 0 of 440 |
| A look-alike from behind labelled "not target": same cloth without print / plain blue / navy / another print | 15 / 13 / 13 / 11% | 41 / 46 / 28 / 37% |
| The wearer's crops with a firm label | 54% | 76% |

In these stills whoever is seen from behind in a blue top is never the wearer.

**5. How back views are labelled has moved the real score more than anything else, three times:** version 3.5's pilot 48.5%, with backs showing 30 px of print labelled target again 64.2%; version 3.6's pilot 60.7%, with the wearer's backs made "can't tell" 54.4%; and row 4.

**6. Shorter and averaged training is steadier on the real photos:** version 3.2's stills at 12 epochs 68.9% (68 to 70 between runs), at 25 epochs 65.2% (61 to 70), at 100 epochs 63.2% (57 to 71); averaged runs 70.4% (69 to 71). By the rule of [[projects/drone/findings/finding-223-longer-training-does-not-help-the|finding 223]] 12 epochs is not proven better (+3.7, -1 to 8).

**7. The cut-off from rendered validation crops runs from 0.13 to 0.89 over these models and lets through 0.5 to 7.0% of the real others.** It foretells nothing about real pictures ([[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]]).

## What this does not show

- Which difference of row 4 does the harm, or whether it is another: [[projects/drone/problems/D16-what-in-version-3-6s-plain-stills-lowers|D16]], trainable from the stills there are.
- The real photos are a phone's on two days; ranges of single comparisons are about 7 points either way.

## Record

`tools/audit/variants_table.py`, output `tools/audit/results/2026-12-17/variants_table.txt`.

## Leads to

[[projects/drone/problems/D16-what-in-version-3-6s-plain-stills-lowers|D16]], [[projects/drone/problems/C29-the-plain-stills-never-show-the-wearer|C29]], [[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]]
