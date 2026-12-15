---
title: >-
  Finding 78: A size floor for side views only is level with the back-view rule alone once thresholds are matched; candidate 4 is closed
category: projects
tags: [drone, finding, audit]
node: finding
id: 78
number: 78
status: recorded
when: 2026-12-09 16:46-17:00
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T08:26:30Z
summary: >-
  A size floor for side views only is level with the back-view rule alone once thresholds are matched; candidate 4 is closed
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 78: A size floor for side views only is level with the back-view rule alone once thresholds are matched; candidate 4 is closed

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

*Times corrected 2026-12-10 (problem P2): the trainings' weights are stamped 16:46-16:58 and the output 17:00; 19:50-20:35 was written earlier by mistake.*

## What was found

**A size floor for side views only is level with the back-view rule alone once thresholds are matched; candidate 4 is closed** (2026-12-09 16:46-17:00; recipe `cls_v3.2_a_backs80_side80`, five seeds at 192 px; `tools/audit/results/2026-12-09/side80.txt`). Rule: the back-view rule plus side views (60-120 degrees) under 80 px a side filed under "can't tell" (24 target and 42 not-target training crops). Targets found at a matched 2% wrong-accept rate, against the back-view rule alone: version 3.2's test 0.728 against 0.761, version 3.3 pilot's 0.705 against 0.664, version 3.1's 0.764 against 0.768; the seed ranges overlap on all three. Unlike the blanket floor (finding 77) it keeps the front views (accepted 0.960 against 0.980 on version 3.2's test). At its own threshold (0.104 against 0.028) it accepts far fewer wrong people (version 3.3 pilot's test 2.0% against 5.6%; the plain look-alike 1.2% against 7.8%) and finds fewer targets (0.699 against 0.778): that is the threshold's doing, as finding 69 found, not the rule's. So no gain to carry into a version. Both label rules together still score below plain version 3.2 on the still crops at matched thresholds (0.728 against 0.791 on version 3.2's test); the back-view rule earned its place on the lock replay (finding 70), not on the crops. Not run on the video test, for the reason in finding 77.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
