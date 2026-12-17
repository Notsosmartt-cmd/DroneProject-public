---
title: >-
  Finding 227: Real misses go with bright cloth, dark pictures and small size, not with covering, overlap or cut people
category: projects
tags: [drone, finding, audit]
node: finding
id: 227
number: 227
status: recorded
sources:
  - "conversation"
created: 2026-12-17T07:01:16Z
updated: 2026-12-17T07:01:16Z
summary: >-
  Real misses go with bright cloth, dark pictures and small size, not with covering, overlap or cut people
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 227: Real misses go with bright cloth, dark pictures and small size, not with covering, overlap or cut people

## What was found

*2026-12-17, finished by 02:04 (commit c7bc15d). The owner asked how the rendered data can do better on real photos without ever more variation. The 729 real crops of the wearer labelled target (2026-12-12; read, not copied), the saved answers of the averaged version 3.2 model, found = over the cut-off that lets through 2% of the real others (67% found). Six web searches. Nothing trained.*

**1. What goes with a miss, and where the rendered crops sit:**

| Property of the real crop | Found: lowest / middle / highest third | Real, middle half | Rendered 3.2 | Rendered 3.6 |
|---|---|---|---|---|
| Brightness of the cloth | 72 / 67 / **62%** | 44% (31-51) | 29% (23-36) | 37% (28-47) |
| Brightness of the whole crop | **57** / 73 / 72% | 40% (37-42) | 40% (37-42) | 42% (39-45) |
| Size | 63 / 63 / 75% | 329 px (203-587) | 133 px (91-203) | 128 px (93-234) |
| Light to dark inside the cloth | 62 / 69 / 70% | 28% (16-39) | 17% (11-24) | 21% (14-31) |
| Saturation of the cloth | 68 / 56 / 77% | 56% (50-69) | 60% (45-73) | 51% (40-66) |

With all properties in one fit, these five stand clear: cloth brightness (odds of being found x0.58 for one spread brighter), crop brightness (x1.51), shade in the cloth (x1.46), size (x1.33), saturation (x1.27).

**2. What does not go with a miss:**

| | Found, with / without |
|---|---|
| Somebody over 20% of the wearer's box (243 crops) | 68 / 67% |
| Hidden in part by an object (67) | 64 / 68% |
| Cut by the picture's edge (33) | 70 / 67% |

Nor sharpness (68 / 67 / 66% by thirds), the crop's contrast, or the hue of the cloth (the third nearest the rendered hue is found least, 63%).

**3. So the variation of versions 3.5 and 3.6 was aimed where the real misses are not** (things in front, people beside, people cut by the frame), and the misses are where the renders differ in a few plain measures: the real shirt is often brighter than any rendered one, some real pictures are darker, and the real wearer is two to three times larger. The same model with version 3.6 added shows the same pattern (69 / 65 / 57% by cloth brightness).

**4. This corrects [[projects/drone/plan/data-version-3-7|version 3.7's plan]]:** its row 7 put the hue first (218 against 224 degrees); the hue shows no effect, the cloth's brightness the strongest of all. Direct sun, left out as "a rendered fault" ([[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]]), may be the same thing seen from the other side: a sunlit shirt is a bright one. ^[inferred]

**5. Published ways to do better on real pictures from rendered ones without widening the variation:**

| Way | Source | For this project |
|---|---|---|
| Which settings of a simulator matter differs from task to task; they are found by test, and more of every kind is not better | [Mishra and others, 2022](https://arxiv.org/abs/2112.00054) | row 1 above is that test, read from the real crops |
| Fit the generator's ranges to the real pictures' own measures, by machine or by hand | [Kar and others, 2019](https://arxiv.org/abs/1904.11621); [Prakash and others, 2019](https://arxiv.org/abs/1810.10093) | sizes, cloth brightness, dark pictures: three ranges to fit |
| Render nearer to real and the gap all but goes, with no adaptation at all | [Wood and others, 2021](https://arxiv.org/abs/2109.15102) | the cloth's brightness and shade; version 3.6 went half way |
| Give rendered pictures the real ones' overall tone with a simple transform, no training | [Yang and Soatto, 2020](https://arxiv.org/abs/2004.05498) | a tone step on the stills there are (test T7); real pictures give numbers only, none is copied |
| Mixed ready-made augmentation makes a model sturdier to pictures unlike its own | [Hendrycks and others, 2020](https://arxiv.org/abs/1912.02781) | switched off here; test T4 |
| Work out the model's inner averages again on unlabelled pictures of the new kind | [Li and others, 2016](https://arxiv.org/abs/1603.04779); [Nado and others, 2020](https://arxiv.org/abs/2006.10963) | uses real pictures inside the model, without labels: the owner's to allow |
| Keep the pretrained model's general features | [Kumar and others, 2022](https://arxiv.org/abs/2202.10054) | test T3 |

The searches gave summaries; the papers' tables were not opened.

## What this does not show

- Cause: a bright shirt may stand for sun, a near camera or a blown-out picture. T7 tests the brightness itself.
- The drone's camera: these are a phone's pictures on one day.

## Record

`tools/audit/real_miss_factors.py`, output `tools/audit/results/2026-12-17/real_miss_factors.txt`.

## Leads to

[[projects/drone/plan/training-tests|the training tests]], [[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]], [[projects/drone/problems/C25-the-rendered-shirt-is-a-third-darker|C25]], [[projects/drone/problems/C16-targets-in-direct-sun-are-called-not|C16]]
