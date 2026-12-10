---
title: >-
  Finding 73: The sleeve outline does not reach 0.9 with the settings the model has
category: projects
tags: [drone, finding, audit]
node: finding
id: 73
number: 73
status: recorded
when: 2026-12-09 17:00
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The sleeve outline does not reach 0.9 with the settings the model has
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 73: The sleeve outline does not reach 0.9 with the settings the model has

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**The sleeve outline does not reach 0.9 with the settings the model has** (2026-12-09 17:00; scratch copies of the people code, nothing rendered; `tools/audit/results/2026-12-09/sleeve_outline.txt`). Now 0.885. Counting the body panel round the top of the arm as sleeve (the seam moved to the shoulder, six settings) made it worse: 0.873 down to 0.821, because the sleeve then measures 28-32 cm flat 10 cm down against 21.9 on the shirt. A wider cuff, faster growth at the shoulder and a larger radius reach 0.889 at best. What is left is in two places: 5 cm below the seam the model is 16.4 cm flat against 24.2, and 25-30 cm down it is 19.8 and 15.6 against 16.8 and 13.2. The torso outline stays 0.919. (The reading that the arm is too thick there, and that a sleeve mesh of its own is needed, was wrong: finding 74.)

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
