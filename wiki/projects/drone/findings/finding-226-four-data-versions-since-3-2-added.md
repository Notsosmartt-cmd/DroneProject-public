---
title: >-
  Finding 226: Four data versions since 3.2 added variation and none raised the real-photo score; the training recipe never changed
category: projects
tags: [drone, finding, audit]
node: finding
id: 226
number: 226
status: recorded
sources:
  - "conversation"
created: 2026-12-17T06:54:03Z
updated: 2026-12-17T06:54:03Z
summary: >-
  Four data versions since 3.2 added variation and none raised the real-photo score; the training recipe never changed
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 226: Four data versions since 3.2 added variation and none raised the real-photo score; the training recipe never changed

## What was found

*2026-12-17, finished by 02:04 (commit c7bc15d). The owner asked: are better ways of making data and training being put in, or only more variation and noise? Read from the versions' records, the training settings and `tools/audit/variants_table.py`; eight web searches for published practice. Nothing trained.*

**1. The real-photo score has not risen since version 3.2.** Wearer's crops found when 2% of others are let through, five runs:

| Version | What it added | Real photos |
|---|---|---|
| 3.2 (all stills; 422 stills) | the camera grid | 63 to 65%; 64% |
| 3.3 pilot | body states, things worn, longer sleeve lettering | 50% |
| 3.5 pilot | near band, flown places, cut people, snow and sun, four other prints, the 80 px back rule | 49% (64% without that rule) |
| 3.6 pilot | 30 px back rule, tall stills, cloth look, people beside, things in front | 61% |
| 3.6 again, added to 3.2 | the same, one job a still | 58% |

Each added kinds of picture. Two changes aimed at realism (the cloth's look, the lettering); the rest is variation.

**2. The training has been the same since version 3.2:** the stock small classifier, every layer trained from the first step, 25 epochs, stopped on rendered validation crops, the library's ready-made augmentation switched off (`auto_augment=None`), hue 0.008, erasing 0.2 (`tools/audit/scoreboard.py`). Tried beside it: picture size, hue, epochs. Validation accuracy is level from about epoch 5.

**3. The largest real gains measured came from the training side, in one day:** averaging the runs +5.2 and +10.7 points; 12 epochs in place of 25 +3.7, not proven ([[projects/drone/findings/finding-223-longer-training-does-not-help-the|finding 223]], [[projects/drone/findings/finding-225-more-stills-do-not-raise-the|finding 225]]). No data version gave a gain on the real photos.

**4. What did get better is the judging:** fixed tests, marks written first, five runs with ranges, same-size controls, one job a still. It is why the above can be seen.

**5. Published practice, and where this project stands:**

| Practice | Source | Here |
|---|---|---|
| Training every layer of a pretrained model from the start bends its general features towards the training pictures and loses on other pictures; training the last layer first, then all (or lower rates for early layers), keeps them: about 10 points better off the training kind in ten sets | [Kumar and others, 2022](https://arxiv.org/abs/2202.10054) | not tried. One paper on rendered data found freezing early layers harmful ([Tremblay and others, 2018](https://arxiv.org/abs/1804.06516)), so it is to be tested, not assumed |
| Averaging the weights of several trained runs is better on shifted pictures at no cost | [Wortsman and others, 2022](https://arxiv.org/abs/2203.05482) | found here on 2026-12-16; proposed as standard |
| How the model is picked matters as much as the method; picking on held-out *kinds* of data is the honest way | [Gulrajani and Lopez-Paz, 2021](https://arxiv.org/abs/2007.01434); [Li and others, 2022](https://arxiv.org/abs/2202.00563) | models are stopped and cut off on crops of their own generator. Five generators exist: one can always be held out |
| A cut-off or confidence set on the training kind does not hold on shifted pictures; several models together hold best | [Ovadia and others, 2019](https://arxiv.org/abs/1906.02530) | measured here: cut-offs 0.13 to 0.89 ([[projects/drone/findings/finding-224-why-version-3-6-loses-on-the|finding 224]]) |
| Rendered pictures laid out as the task really looks beat pictures varied at random | [Prakash and others, 2019](https://arxiv.org/abs/1810.10093) | versions 3.3 to 3.6 widened; version 3.7's rows 1 to 4 match sizes, views and clothes to the real crops |
| A small number of real pictures in the last step of training closes much of the gap (12 to 24 pictures in one study) | [Tremblay and others, 2018](https://arxiv.org/abs/1804.06516); [arXiv 2212.04790](https://arxiv.org/abs/2212.04790); [arXiv 2211.16066](https://arxiv.org/abs/2211.16066) | ruled out by the project's own rules: real footage is test only, and nothing is planned on more footage. The owner's to weigh |

The searches gave summaries; the papers' tables were not opened.

**6. So:** mostly variation has been added, and it has not helped on real pictures. The order of work is turned round in [[projects/drone/plan/data-version-3-7|version 3.7's plan]]: the training recipe and the way a model is picked first (minutes a run, no render), data after, and only what the real crops show missing.

## What this does not show

- That any of the untried practices helps here: each is a row with a test.
- The real photos are a phone's on two days; the drone's camera is softer.

## Record

`tools/audit/results/2026-12-17/variants_table.txt`; `tools/audit/scoreboard.py` (`TRAIN`); a run's `args.yaml` and `results.csv` under `sim/shirt_render/runs/audit/scoreboard/cls_p_all_192/seed1/`.

## Leads to

[[projects/drone/plan/data-version-3-7|data version 3.7 (proposed)]], [[projects/drone/plan/data-version-process|the process]], [[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]]
