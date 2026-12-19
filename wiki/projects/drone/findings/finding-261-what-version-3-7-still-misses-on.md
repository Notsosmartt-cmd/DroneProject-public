---
title: >-
  Finding 261: What version 3.7 still misses on the real photos: the wearer from behind, in odd poses and sharing the crop; strangers with prints and patterns
category: projects
tags: [drone, finding, audit]
node: finding
id: 261
number: 261
status: recorded
sources:
  - "conversation"
created: 2026-12-19T14:37:47Z
updated: 2026-12-19T14:37:47Z
summary: >-
  Of 729 real crops of the wearer 137 are missed by versions 3.2, 3.6 and 3.7 alike; by eye about 4 in 10 of a sample are back views with only the sleeve lettering, the rest crouching or climbing, sharing the crop or cut close; the strangers 3.7 answers highest wear a patterned fleece or white prints on dark tops, often with a piece of the wearer's shirt in the crop
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Finding 261: What version 3.7 still misses on the real photos: the wearer from behind, in odd poses and sharing the crop; strangers with prints and patterns

*2026-12-19, 09:33 to 09:37, from saved answers and the real crops of 2026-12-12 (read, not copied; nothing picked or tuned on them). Averaged models of versions 3.2, 3.6 and 3.7 at 192 px, the main classifier alone. Asked by the owner: go on looking at the versions for what to improve.*

## What was found

**1. Version 3.7 gained everywhere, most where the others were weakest.** The wearer found at 2% of real others let through:

| | 3.2 | 3.6 | 3.7 |
|---|---|---|---|
| all 729 crops | 66% | 64% | **78%** |
| mall / park / playground / parking lot | 72 / 70 / 45 / 78% | 70 / 65 / 51 / 79% | 78 / 80 / **69** / 91% |
| under 150 px / 150 to 400 / larger | 50 / 66 / 72% | 55 / 61 / 72% | 67 / 77 / 84% |
| real others over its own cut-off | 0.7% | 5.1% | 1.8% |

**2. What still goes with a miss** (`real_miss_factors.py`, thirds of each property; version 3.2 beside it):

| Property | 3.7: lowest / middle / highest third | 3.2 |
|---|---|---|
| Cloth brightness | 78 / 81 / 77% | 72 / 67 / 62%: **the bright-cloth fault is gone** |
| Light to dark inside the cloth | **73** / 82 / 81% | 62 / 69 / 70% |
| Brightness of the whole crop | **73** / 81 / 82% | 57 / 73 / 72% |
| Size | 75 / 77 / 84% | 63 / 63 / 75% |
| Hidden by an object (67 crops) | **67%** against 80% without | 64 against 68% |

Flat-looking cloth and dark crops are still missed more often; the rendered cloth's range from light to dark is still short (22% against the real 28%). Things in front, which did not matter for the older versions, now do.

**3. 137 crops (19%) are missed by all three versions,** 417 found by all, 69 found only by 3.7, 20 lost by it. A sample of 60 of the 137 and of 24 of the 417, looked at by eye (counts are a judgement, not a label pass):

- **found by all:** nearly all show the heart on the chest, the wearer upright and alone in the crop;
- **missed by all:** about 24 of 60 are **back views**, where only the sleeve lettering tells; about 10 **crouch, bend, sit or climb** (the playground); about 14 **share the crop** with the other person, who is partly in front; the rest are cut close (an arm, head and shoulders), in dappled shade or blurred.

So on real pictures the main classifier reads the chest print and little else. Close up the torso classifier answers for backs ([[projects/drone/findings/finding-255-the-new-torso-classifier-locks-a|finding 255]]); under 200 px nothing does.

**4. The 48 real strangers version 3.7 answers highest:** most are one person in a brown fleece with a white pattern, in many of them **with a piece of the wearer's blue shirt in the crop**; the rest are small people in **dark tops with a white print** or lettering, and one grey sweatshirt with lettering. Training has neither: no stranger wears a pattern or a print on another colour ([[projects/drone/problems/C30-nobody-in-the-stills-wears-a-patterned|C30]]), and a stranger's crop that the wearer shares is left out of training by the shared-crop rule, so "a stranger with some of the shirt in the box" is never shown as "not target".

## What this does not show

- Counts by view and pose: the real crops carry no such labels, so point 3 rests on a sample by eye.
- The pair: these are the main classifier's answers alone.
- One wearer, one companion, two days, a phone.

## Record

`tools/audit/results/2026-12-19/real_miss_factors_v37.txt`, `real_accepts_three_versions.txt`; the sheets looked at are not kept (faces).

## Leads to

[[projects/drone/plan/data-version-next|The next version]]: rows 8 to 10 and the count to make first.
