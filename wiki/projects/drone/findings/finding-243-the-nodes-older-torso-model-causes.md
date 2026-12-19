---
title: >-
  Finding 243: The node's older torso model causes most of version 3.7's time on strangers in three of its five runs
category: projects
tags: [drone, finding, audit]
node: finding
id: 243
number: 243
status: recorded
sources:
  - "conversation"
created: 2026-12-18T22:49:38Z
updated: 2026-12-18T22:49:38Z
summary: >-
  In runs 1, 4 and 5 of version 3.7 most of the seconds locked on strangers are one person in a patterned fleece, because the older torso model calls it the shirt on 80% of crops whenever the shirt model cannot tell; runs 2 and 3 miss the mark for other reasons
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-18
---

# Finding 243: The node's older torso model causes most of version 3.7's time on strangers in three of its five runs

## What was found

Why version 3.7 misses mark 3 ([[projects/drone/findings/finding-241-version-3-7-finds-the-wearer-on|finding 241]]), read from the node's logs on the real clips of 2026-12-12 and from the models asked by themselves. The clips are a reference only: nothing is picked or tuned on them.

**1. Version 3.7 recognises the wearer as often as today's model; what differs is the strangers.** One labelled frame a second, the node's answers:

| Model (128 px) | "Target" on the wearer, 731 | "Target" on others, 1,694 | of those 200 px and taller, 409 | smaller, 1,285 | Locked on others | of it the fleece | everybody else |
|---|---|---|---|---|---|---|---|
| **Today's (3.2 run 1)** | 60% | 2.7% | 3.7% | 2.4% | 30 s | 4 s | 26 s |
| 3.2 run 2 | 54% | 2.1% | 3.9% | 1.6% | 21 s | 3 s | 18 s |
| 3.2 run 3 | 47% | 2.7% | 6.4% | 1.5% | 32 s | 4 s | 28 s |
| 3.7 run 1 | 62% | 11.3% | 31.8% | 4.7% | 151 s | 82 s | 69 s |
| 3.7 run 2 | 58% | 4.5% | 3.4% | 4.9% | 49 s | 7 s | 42 s |
| 3.7 run 3 | 61% | 2.5% | 3.4% | 2.2% | 48 s | 16 s | 32 s |
| 3.7 run 4 | 60% | 4.8% | 13.0% | 2.3% | 89 s | 59 s | 30 s |
| 3.7 run 5 | 61% | 6.6% | 20.3% | 2.3% | 102 s | 72 s | 30 s |

(This count gives 1 or 2 s more than the scorer's totals in finding 241; the marks are judged on the scorer's.) "The fleece" is one person in a brown fleece with a bold white pattern, in two stretches of clips 2642 and 2643, 200 px and taller.

- **Runs 1, 4 and 5:** the fleece is 54, 66 and 71% of their seconds on strangers. Without it runs 4 and 5 stand at 30 s, near today's model; run 1 does not.
- **Runs 2 and 3:** it is 14 and 33%. Run 2 lets in smaller strangers (4.9% against 2.4%). Run 3 misses narrowly on both counts (66.9% against 67.7%, 46 s against 35).

**2. The shirt model hardly ever calls the fleece the shirt; the torso model does.** For people 200 px and taller the node takes the "target" of a second model, which sees the upper body only, wherever the shirt model says "can't tell" ([[projects/drone/rounds/R014-the-torso-crop-only-where-the-whole|R014]]). It was trained on version 3.2's stills and version 3.3's pilot and never again ([[projects/drone/problems/D18-the-torso-model-still-knows-only-version|D18]]). Asked by themselves on 151 crops of the fleece:

| Model | "Target" | "Can't tell" | "Target" with the torso model's word |
|---|---|---|---|
| **Torso model alone** | **80%** | 0% | |
| Version 3.2, runs 1 to 5 | 1, 2, 2, 2, 4% | 0, 5, 5, 36, 3% | 1, 5, 7, 31, 5% |
| Version 3.7, runs 1 to 5 | 2, 1, 5, 4, 10% | 56, 1, 5, 26, 15% | 47, 1, 7, 27, 23% |

The three runs that hesitate on the fleece are the three that lock on it. On the wearer (383 crops, 200 px and taller) the same rule adds 4 to 11 points of "target", which is why it is there.

**3. Neither model has seen a patterned top that is not blue.** Rendered strangers wear plain coloured tops or blue ones ([[projects/drone/problems/C30-nobody-in-the-stills-wears-a-patterned|C30]]). That this is why the fleece is taken for the shirt is inferred, not tested: blurring or recolouring the fleece on the crops moved the shirt models' answers both ways.

**4. Today's model was version 3.2's best run of five on the real photos:** 64% of the wearer found at 2% of others let through, against 59, 51, 58 and 47% (version 3.7 at 128 px: 59, 59, 68, 67, 66%). Through the node's chain (18:11) it is the best of the five as well:

| Run | 3.2: on the wearer | on others | 3.7: on the wearer | on others |
|---|---|---|---|---|
| 1 | **67.7% (today's)** | **29 s** | 54.5% | 149 s |
| 2 | 63.7% | 20 s | 59.0% | 48 s |
| 3 | 61.5% | 31 s | 66.9% | 46 s |
| 4 | 58.0% | 114 s | 62.8% | 87 s |
| 5 | 58.7% | 76 s | 59.0% | 101 s |
| Mean | 61.9% | 54 s | 60.4% | 86 s |

So mark 3 asked version 3.7 to equal a lucky run: none of version 3.2's other four runs passes it on the wearer either. Run against run the two versions are level on the wearer; version 3.7 is longer on others, with overlapping ranges (20 to 114 s, 46 to 149 s). Run 4 of version 3.2, the one that hesitates on the fleece (point 2), was expected to do badly before it was run, and has the most seconds on others of its version. Version 3.7's averaged 128 px model: 60.0% and 38 s.

**5. Mark 5 (steadiness) was missed upwards.** Single runs at 192 px on the real photos: version 3.7 79, 70, 66, 57, 57%, version 3.6 54, 54, 50, 57, 57%. The worst run of version 3.7 equals the best of version 3.6; the wider spread is from better runs. At 128 px version 3.7's runs are closer together than version 3.2's (9 points against 17).

**6. Confirmed on the chain (18:11 to 18:57): without the torso model version 3.7's seconds on strangers halve.** The same models and clips, the torso model switched off (`classifier_torso_min_h=99999`):

| Model | On the wearer, with it | without | On others, with it | without |
|---|---|---|---|---|
| **Today's (3.2 run 1)** | 67.7% | 66.9% | 29 s | 29 s |
| 3.7 run 1 | 54.5% | 61.3% | 149 s | 63 s |
| 3.7 run 2 | 59.0% | 59.5% | 48 s | 44 s |
| 3.7 run 3 | 66.9% | 66.1% | 46 s | 34 s |
| 3.7 run 4 | 62.8% | 64.6% | 87 s | 33 s |
| 3.7 run 5 | 59.0% | 61.5% | 101 s | 45 s |
| **3.7, mean** | 60.4% | 62.6% | 86 s | 44 s |

Runs 3 and 4 then stay under the mark's 35 s on others; no run reaches 67.7% on the wearer, so mark 3 stays missed. Runs 1, 2 and 5 still let in more strangers than today's model. Version 3.2's other four runs were not run without it.

**7. What is left is version 3.7's own: white prints on dark tops (19:05).** Two people in clip 2647, 62 to 83 px, eight labelled seconds each, "target" over five runs:

| Stranger | Version 3.2 | Version 3.7 |
|---|---|---|
| A dark sweater with a white graphic across the chest | 9 of 40 (today's model 0 of 8) | **31 of 40** |
| A dark hoodie with a white print on the back | 3 of 40 (0 of 8) | 15 of 40 |

This is without the torso model, which is not asked under 200 px. While the lock sat on a stranger (torso model off), today's model answered "not target" in 25 of 29 s: the lock had passed to the wrong person and was draining. Version 3.7's runs give about as many such seconds (18 to 31) and add "target" (7 to 17 s against 4) and "can't tell" (1 to 12 s against 0), which keep the lock where it is.

Likely cause, not tested: change 3 dressed 93% of the new long-sleeved strangers in the background in plain tops and 2% in a print (12 to 18% in the versions before), and every print on a stranger was on blue. A white print on a dark top is then something the model has only seen on the wearer.

## What this does not show

- That the torso model should be switched off: it was adopted because it confirms the wearer from behind at close range in Gazebo ([[projects/drone/rounds/R014-the-torso-crop-only-where-the-whole|R014]]), which these clips hardly show.
- How often such a garment matters: one person, one day, a phone's camera.
- Which of version 3.7's six changes did what: [[projects/drone/findings/finding-247-version-3-7s-gain-on-the-real|finding 247]].

## Record

- 2026-12-18, 17:38 to 17:50. `python tools/audit/torso_overrule.py`, output `tools/audit/results/2026-12-18/v37_torso_overrule.txt` (processor only). Who the stranger is was looked at by eye on 25 crops, not kept in git (faces).
- Chain of version 3.2's other runs: `tools/audit/results/2026-12-18/v37_real_chain_why.log` (17:29 to 18:11); without the torso model: `v37_real_chain_notorso.log` (18:11 to 18:57).

- Printed strangers: `python -I tools/audit/printed_strangers.py`, `tools/audit/results/2026-12-18/v37_printed_strangers.txt`.

## Leads to

- [[projects/drone/findings/finding-248-the-torso-classifier-trained-on-version|finding 248]]: the torso classifier trained again, and the pairs on the chain.
- [[projects/drone/problems/D18-the-torso-model-still-knows-only-version|D18]]: the torso model trained again on the stills version 3.7 trains on, no render; from then on the two models are tested as a pair.
- [[projects/drone/problems/C30-nobody-in-the-stills-wears-a-patterned|C30]]: strangers in patterned tops, for the next version.
- Provisional, until both tests are in: today's model stays on the drone, and version 3.7 is proposed as the base of the next version. The decision is the owner's.
