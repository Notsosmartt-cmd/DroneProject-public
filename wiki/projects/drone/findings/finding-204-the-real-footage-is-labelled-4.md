---
title: >-
  Finding 204: The real footage is labelled: 4,695 crops of 12 December and 256 of 3 December, by two passes and a third look
category: projects
tags: [drone, finding, audit]
node: finding
id: 204
number: 204
status: recorded
sources:
  - "data/real-footage-review-2026-12-15/labels/README.md"
created: 2026-12-15T20:28:41Z
updated: 2026-12-15T20:28:41Z
summary: >-
  The real footage is labelled: 4,695 crops of 12 December and 256 of 3 December, by two passes and a third look
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-15
---

# Finding 204: The real footage is labelled: 4,695 crops of 12 December and 256 of 3 December, by two passes and a third look

*Done 2026-12-15, 12:30-15:40 EST, at the owner's request ("label the rest of the data appropriately, log what you did, why and how"). No training, no render.*

## What was found

**What was done.** Every person the stock detector found in the real footage now has two labels: what the crop shows (target, not target, can't tell, or no person) and who it is (the wearer, someone else, unsure, or both in one box). Both sets are registered as test-only pools.

| Pool | Crops | Target | Not target | Can't tell | No person |
|---|---|---|---|---|---|
| `real_2026-12-12`: six clips, 1,215 frames | 4,695 | 729 | 3,719 | 145 | 102 |
| `real_2026-12-03_evidence3`: the wearer alone | 256 | 234 | 0 | 19 | 3 (legs only) |

In the footage of 2026-12-12 the wearer is in 794 crops, and in 27 more with another person in the same box. `frames.csv` gives the wearer's box in each of the 758 frames that have one.

**Why.** Only 202 of the 4,695 were labelled, by one look with the shirt model's answer in view ([[projects/drone/findings/finding-166-the-shirt-model-agreed-with-132|finding 166]]); nothing said which box is the wearer; the crops of 2026-12-03 were labelled by who it is and still owed the three-way label ([[projects/drone/problems/D14-the-scoreboard-has-no-real-crops-labelled|D14]], `docs/DATA_POOLS.md`).

**How.**

| Step | What | Result |
|---|---|---|
| 1 | Chosen for a look by eye: all 1,099 outdoor crops, the 1,081 mall crops with blue on the upper body or an unsure model, and the 256 of 2026-12-03 | 2,436 crops |
| 2 | Two passes by reviewers who saw no model's answer and not each other's labels; one in time order, one shuffled | same label for what shows on 94.6% (kappa 0.91), for who on 96.8% (kappa 0.94) |
| 3 | A third look at every crop the passes differed on, larger, with the frame's other boxes at hand | 174 crops settled |
| 4 | The other 2,515 mall crops marked "not target" by a colour rule (no blue on the upper body); 288 drawn at random looked at | none showed the shirt; 265 plainly other people, 11 too dark or small to judge, 12 not a person |
| 5 | The 242 frames where the detector found nobody, looked at once | nobody in 201, other people in 15, the wearer in 23, unsure 3 |
| 6 | Checks | no frame with two separate wearers; the pool tool reads both pools and refuses them for training |

- **The 202 earlier labels:** 162 stand. 39 of its 53 "can't tell" became target (12) or not target (27), and 1 was not a person. All 69 targets and 80 not-targets stand.
- **Two things the third look found.** About 70 of the 174 were a statue and a shop display the detector had boxed as people, now "no person". About 25 were one box round the wearer and a companion together, now "both".
- Where a crop sat between "print in view" and "can't tell", it went to "can't tell".

## What this does not show

- A second day or a second wearer: both sets are one day each. They stay reference sets, test only.
- People as reviewers: the passes and the third look were made by an AI model at three separate sittings. They are independent of the shirt model, not of each other's kind.
- "Both" and "no person" outside the crops looked at: about 4% of the 2,227 colour-rule crops are likely objects, and 4% too dark to judge.

## Record

- `data/real-footage-review-2026-12-15/labels/`: `make_sheets.py`, `merge_labels.py`, `organize.py`, `README.md`, and the labels alone as `labels_real_2026-12-12.json` and `labels_real_2026-12-03_evidence3.json`.
- On this machine only (people's faces): `sources/downloads/real_2026-12-12/` and `sources/downloads/real_2026-12-03_evidence3/`, each with `MANIFEST.md`, `labels.csv` and `crops/test/<label>/`; the sheets, each pass as written, the settled codes and `merge.txt` are in the first one's `work/`.
- `sim/shirt_render/data_pools.json`: both pools, kind real, scheme evidence3, allowed for test only. The frozen pool `real_2026-12-03` is untouched; its note points to the new one.

## Leads to

[[projects/drone/findings/finding-205-in-the-real-footage-another-person|finding 205]]: what the labels show. [[projects/drone/problems/D14-the-scoreboard-has-no-real-crops-labelled|D14]]: the scoreboard column is what is left. [[projects/drone/problems/L16-the-lock-chain-has-not-been-run|L16]]: the lock can now be scored on the clips.
