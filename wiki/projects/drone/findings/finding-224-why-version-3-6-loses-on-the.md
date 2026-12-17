---
title: >-
  Finding 224: Why version 3.6 loses on the real photos: a lax cut-off, missing middle sizes, too many blue tops and no close back views
category: projects
tags: [drone, finding, audit]
node: finding
id: 224
number: 224
status: recorded
sources:
  - "conversation"
created: 2026-12-17T06:18:19Z
updated: 2026-12-17T06:18:19Z
summary: >-
  Why version 3.6 loses on the real photos: a lax cut-off, missing middle sizes, too many blue tops and no close back views
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 224: Why version 3.6 loses on the real photos: a lax cut-off, missing middle sizes, too many blue tops and no close back views

## What was found

*2026-12-17, finished by 01:52 (commit 54ea2a9). Asked by the owner: for each fault of version 3.6 (rendered again, 3.6.2), why? Nothing trained or rendered: the saved answers of the trained models on the real photos of 2026-12-12 (729 crops of the wearer, 3,739 of others), and the crops of both versions measured. Real crops read, not copied.*

**1. "It accepts 7.0% of other people" is the cut-off, not the people.** Each model takes its cut-off from the rendered validation crops (2% of other people there). Half of that set comes from version 3.6's own generator, so the new model tells it apart almost perfectly and its cut-off lands low:

| | Cut-off, five runs | Real others above it |
|---|---|---|
| Version 3.2 | 0.53 to 0.95 | 0.9% |
| With version 3.6 | 0.11 to 0.17 | 7.0% |
| With version 3.6, averaged | 0.26 to 0.30 | 5.1% |

4.0% of the real others score between its cut-off and 0.5. They are of every kind alike (dark tops 7.8%, blue 6.8%, grey or white 6.2%, other colours 6.4%), which a weakness for look-alikes would not give. The same lax cut-off is why it "finds more of the wearer" (67% against 53%).

**2. At the same strictness on the real photos (2% of the real others) the single runs do lose, the averaged ones hardly:**

| | Wearer found | 150 to 400 px | Park | Others let in: blue tops (97) | dark tops (1,630) |
|---|---|---|---|---|---|
| Version 3.2, single runs | 61% | 60% | 64% | 5.8% | 1.4% |
| With 3.6, single runs | 54% | 51% | 54% | 1.6% | 2.3% |
| Version 3.2, averaged | 66% | 66% | 70% | 3.9% | 1.2% |
| With 3.6, averaged | 64% | 61% | 65% | 2.5% | 2.7% |

Five of the seven points go when the runs are averaged: most of the loss is how differently single runs take real pictures. ^[inferred] What stays: it refuses blue-topped strangers better and dark-topped ones worse.

**3. The cloth's new look is not the cause: it moved towards the real shirt, half way.**

| The wearer's crops | Version 3.2 | Version 3.6 | Real |
|---|---|---|---|
| Cloth brightness | 29% | 38% | 44 to 48% |
| Light to dark inside the cloth | 17% | 21% | 28 to 31% |
| Saturation | 60% | 52% | 54 to 56% |
| Hue | 218 | 218 | 224 |
| Contrast of the whole crop | 11% | 11% | 14 to 15% |

The stronger-contrast look in half of the stills did not raise the contrast measured in the crops.

**4. Sizes: the real wearer is mostly 200 to 550 px, the renders jump over that.**

| Wearer crops | Under 100 px | 100 to 200 | 200 to 400 | 400 to 550 | Over 550 |
|---|---|---|---|---|---|
| Version 3.2 | 33% | 41% | 23% | 3% | 1% |
| Version 3.6 | 28% | 43% | 12% | 5% | 12% |
| Real | 6% | 17% | 38% | 12% | 27% |

The close job's crops are 630 px (544 to 681), the five other jobs 111 to 125 px. Between them, 3.5 to 9 m from the drone, the share fell from 26% to 17%. It is where the new model loses most (row 2).

**5. Other people's tops moved away from real ones.** Blue: 30% of the rendered others in version 3.2, 42% in 3.6, 3% of the real ones. Dark: 22%, 18%, 44%.

**6. From behind and close, the drone's own view when it follows, there is 1 crop in 1,425 of the wearer** (over 400 px, seen from behind; version 3.2: 5 of 803), and none with a firm label. Back views with a firm label are 111 px in the middle. The real photos were taken mostly from the front, so they do not test this either.

**7. The chain on the real clips** ([[projects/drone/findings/finding-220-version-3-6-passes-its-marks-on|finding 220]]) compared models whose answers are on different scales (the cut-offs above) under lock numbers set for today's model, one run each, at 128 against 192 px. It says which model can be flown today, not which data is better.

**8. Two jobs under their mark:** "beside" started at 93% and had nothing to gain; "cover" gained 3.7 (-4 to 11) on 81 crops, which is no verdict.

## What this does not show

- Which of 4, 5 and 6 costs how much: nothing was trained. Each is a candidate with a test.
- The real photos are a phone's, far sharper than the renders (sharpness 672 against 156) and than the drone's camera, on one day.

## Record

`tools/audit/real_accepts.py`, `tools/audit/version_mix.py`, outputs in `tools/audit/results/2026-12-17/`; pictures side by side: `tools/audit/version_sheets.py` (written to `sim/shirt_render/runs/audit/compare_3.2_3.6.2/`, not in git).

## Leads to

[[projects/drone/problems/C26-no-close-views-of-the-wearer-from|C26]], [[projects/drone/problems/C27-wearer-crops-between-200-and-550-px|C27]], [[projects/drone/problems/C28-other-people-in-the-stills-wear-blue|C28]], [[projects/drone/problems/D2-too-few-training-targets-and-thresholds-picked|D2]], [[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]]
