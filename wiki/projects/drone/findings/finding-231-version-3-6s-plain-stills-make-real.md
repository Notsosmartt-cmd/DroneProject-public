---
title: >-
  Finding 231: Version 3.6's plain stills make real strangers look like the wearer; back stills win back 5 points, picking on left-out versions does not help
category: projects
tags: [drone, finding, audit]
node: finding
id: 231
number: 231
status: recorded
sources:
  - "conversation"
created: 2026-12-17T15:15:00Z
updated: 2026-12-17T15:15:00Z
summary: >-
  Training tests T5 and T6: stopping and cutting off on versions left out of training is worse (−3.3 fixed, −3.4 real); adding version 3.6's plain stills lowers the real score through real strangers scored higher (6.4% over the cut-off against 0.9%); the back stills recover 5.0 points averaged, the brighter half of the wearer crops 3.9, neither the back-view labels nor thinning blue strangers raise the found share
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 231: Version 3.6's plain stills make real strangers look like the wearer; back stills win back 5 points, picking on left-out versions does not help

## What was found

T5 and T6 of the [[projects/drone/plan/training-tests|training tests]], today's training recipe (steps 1 and 2 left it in place: [[projects/drone/findings/finding-230-changing-the-training-recipe-on-version|finding 230]]), five runs each, 192 px.

**T5: stopping, picking and cutting off on versions left out of training does not help.** `cls_t_valout` (version 3.2's stills, validation from versions 3.5 and 3.3) against the same stills validated as now: fixed rendered tests −3.3 (−7 to −0), real photos −3.4 (−14 to 4), module test −4.5, back views −9.8. Its real score spreads more between runs (8.3 points against 2.9) and its cut-off is high (0.92). The left-out validation has 182 targets, too few to stop and pick on steadily. Fails its mark; validation stays as now.

**T6: what in version 3.6's plain stills lowers the real score ([[projects/drone/problems/D16-what-in-version-3-6s-plain-stills-lowers|D16]]).**

1. **The loss is in the strangers, not in the wearer.** With the plain stills added (`cls_t_core`), the real score falls to 57.6 single and 60.6 averaged (version 3.2's stills alone, same five seeds: 65.2 and 70.4), while the fixed rendered tests rise (88.3, 91.3 against 84.4, 84.7). Its own cut-off (0.24 against 0.78) lets **6.4% of real strangers** through instead of 0.9%; at that cut-off it finds 70.2% of the real wearer crops, more than version 3.2's 56.8%. The model rates real strangers as more like the wearer; set to the same 2% of strangers, it finds less.
2. **The back stills win back 5 points when averaged** (`cls_t_core_back`): real +5.0 (1 to 9), fixed +0.2, module +1.2. Single runs: real 0.0 (−7 to 7), module +3.1, back views +5.8. Meets T6's mark (5 points, range clear of zero, no fixed loss) on the averaged models only; still 4.8 below version 3.2's stills alone.
3. **Only the brighter half of the wearer crops** (`cls_t_core_bright`, cloth above 39.8%) against only the darker half: real +3.9 (−5 to 12), strangers over the cut-off 2.7% against 5.1%, fixed −1.4. Not proven; it agrees with [[projects/drone/findings/finding-227-real-misses-go-with-bright-cloth|finding 227]] (the real shirt is brighter than the rendered one).
4. **Look-alikes seen from behind as "can't tell"** (`cls_t_core_lb`): real +2.2 single, +2.8 averaged (−1 to 6); fewer real strangers over the cut-off (3.9% against 6.5% averaged). Not proven.
5. **Blue-topped strangers thinned to version 3.2's share** (`cls_t_core_blue`): real +0.8 single, +0.2 averaged; fewer real strangers over the cut-off (3.6% averaged) but the found share does not rise. Not proven.

Why (inferred): every T6 change that lowers the share of real strangers over the cut-off (back-view labels, fewer blue strangers, brighter wearer crops) points the same way: the plain stills teach the model a wearer that looks like many real people (a darker, plainer blue top), so real strangers score high. The back stills add the wearer seen from behind, which real strangers rarely match.

## Record

- 07:31 to 09:52: `bash tools/chain_training_tests.sh t5t6` (35 runs, then averages and comparisons), NVIDIA lane, exit 0. Output: `tools/audit/results/2026-12-17/training_tests_t5t6.log` and `training_tests_t5t6.txt`. References: `cls_t_ref5` (today's recipe seeds 1 to 5) for T5, `cls_t_core` for T6.
- The darker and the brighter half were compared single runs only (the chain does not compare their averages).

## Leads to

- [[projects/drone/plan/data-version-3-7|Data version 3.7]] Part B row 1 (plain stills from every side, the back rule): supported; row 4 (strangers dressed as real people) and row 7 (cloth brightness): pointed the same way, not proven. Row A8 (pick on a held-out version): answered no for `base32`.
- [[projects/drone/problems/D16-what-in-version-3-6s-plain-stills-lowers|D16]]: the cause named as the strangers' scores, with the back stills as the one change that passes.
