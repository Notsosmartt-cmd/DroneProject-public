---
title: >-
  Finding 77: A blanket size floor on firm labels costs readable front views at distance; candidate 4 is not adopted as it stands
category: projects
tags: [drone, finding, audit]
node: finding
id: 77
number: 77
status: recorded
when: 2026-12-09 16:25-16:42
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T08:26:30Z
summary: >-
  A blanket size floor on firm labels costs readable front views at distance; candidate 4 is not adopted as it stands
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 77: A blanket size floor on firm labels costs readable front views at distance; candidate 4 is not adopted as it stands

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

*Times corrected 2026-12-10 (problem P2): the trainings' weights are stamped 16:25-16:39 and the output 16:42; 18:35-19:20 was written earlier by mistake.*

## What was found

**A blanket size floor on firm labels costs readable front views at distance; candidate 4 is not adopted as it stands** (2026-12-09 16:25-16:42; recipes `cls_v3.2_a_size80` and `cls_v3.2_a_backs80_size80` on version 3.2 batch `a`, five seeds at 192 px; `tools/audit/results/2026-12-09/size80.txt`). Rule: the target and the blue, navy and other-print look-alikes under 80 px a side in the render filed under "can't tell" in training and validation (69 of 431 target training crops, 138 not-target). At a matched 2% wrong-accept rate the share of targets found: version 3.2's test 0.791 without the rule, 0.645 with it (0.761 with the back-view rule, 0.646 with both); version 3.3 pilot's test 0.771, 0.699 (0.664, 0.613); version 3.1's test 0.879, 0.869 (0.768, 0.757). Target fronts accepted on version 3.2's test fall from 0.971 to 0.807: finding 71 shows front views are read 96% of the time even at 18-28 m, so the rule teaches the classifier to give up views it can read. Wrong accepts fall (version 3.3 pilot's test 0.067 to 0.032) but less than the targets lost. The test labels keep the pool's rule, so part of the drop is the rule disagreeing with them; the front views it gives up are ones the classifier without the rule gets right. Not run on the video test: its people are mostly 8-15 m away and above 80 px, so the rule would barely act there. A floor that depends on the view (side and back only), or a lower floor, is the refinement still open; the back-view rule (candidate 2) already covers the largest group.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
