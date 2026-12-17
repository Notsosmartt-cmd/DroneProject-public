---
title: >-
  Finding 220: Version 3.6 passes its marks on the renders and loses on the real photos
category: projects
tags: [drone, finding, audit]
node: finding
id: 220
number: 220
status: recorded
sources:
  - "conversation"
created: 2026-12-16T20:09:29Z
updated: 2026-12-16T20:09:29Z
summary: >-
  Version 3.6 passes its marks on the renders and loses on the real photos
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 220: Version 3.6 passes its marks on the renders and loses on the real photos

*2026-12-16, 15:10. Version 3.6 rendered again (1,748 stills, one job a still), added to version 3.2's; 11 training sets of five runs. The marks were written before the render.*

## What was found

| | Version 3.2 alone | With version 3.6 | Change, and the range it can be trusted to |
|---|---|---|---|
| Hard cases, rendered (module test) | 76.6% | 92.6% | **+16.0** (11 to 23) |
| The fixed rendered tests | 84.4% | 89.5% | **+5.1** (1 to 9) |
| Real photos | 65.2% | 58.3% | **-6.9** (-14 to -1) |

The wearer's crops found when 2% of other people's are accepted. The tables by job and by size: `MANIFEST.md` of `sim/shirt_render/synthetic_data/v3.6.2_2026-12-16_one_job_a_still/`.

- **It passes its marks, so it is the base for the next version. It is not put on the drone:** on the only real photos there are it does worse, and the range is clear of zero.
- **Better renders are not better real pictures.** The same was seen before ([[projects/drone/findings/finding-209-the-old-rendered-tests-and-the|finding 209]]). A model is to be chosen by the real clips from now on ^[inferred], the renders only to learn from.
- The plain stills alone lose as much on the real photos (-7.6), so the hard cases are not the cause.

**Averaging the five runs of one training set into one model** (`tools/audit/soup.py`, no training, one model's size on the Pi), on single crops:

| | Hard cases | Fixed rendered tests | Real photos |
|---|---|---|---|
| Version 3.2, five runs | 76.6% | 84.4% | 65.2% |
| Version 3.2, averaged | 79.8% | 84.7% | 70.4%, +5.2 (1 to 10) |
| With version 3.6, five runs | 92.6% | 89.5% | 58.3% |
| With version 3.6, averaged | 95.5%, +2.9 (1 to 5) | 91.9%, +2.3 (0 to 6) | **69.0%, +10.7 (5 to 15)** |

(Four of the five runs in each average, five such averages; they share runs, so the ranges are somewhat too narrow.)

**Through the whole chain on the real clips the order is another one** (16:06; detector, tracker, lock with its present rule, 758 s with the wearer in view; one model each):

| Shirt model | On the wearer | On others, s |
|---|---|---|
| **On the drone today: version 3.2 a, 128 px, run 1** | **67.9%** | **23** |
| Version 3.2, 192 px (`cls_p_base`, run 4) | 57.3% | 161 (126 of them on the companion in the park) |
| the same, averaged | 47.9% | 12 |
| With version 3.6, 192 px (`cls_p_all`, run 4) | 58.6% | 47 |
| the same, averaged | 55.0% | 29 |

- **Nothing new goes on the drone.** Today's model follows the wearer longest there and hardly anybody else.
- **The score on single crops did not foretell it.** On crops each model gets its best cut-off; the lock adds up the raw answers with fixed numbers (lock at +4, drop at -6, "can't tell" left out) that were set with today's model. A model that answers more carefully, as an averaged one does, locks later and less ^[inferred].
- One model each: run 4 of `cls_p_base` and its 126 s on the companion may be that run's bad luck. Picture size (128 against 192) differs too.

Next: the answers of a new model brought to today's scale on the rendered validation set before it is judged in the chain, and all five runs, not one.

## What this does not show

- The real photos are one day, one wearer, a phone at eye level.
- Single photos: the lock adds answers up over time. The chain on the real clips is above.

## Record

`tools/chain_first.sh train`, recipes `cls_p_*`.

## Leads to

[[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]], [[projects/drone/problems/D13-the-measured-camera-look-is-not-in|D13]]
