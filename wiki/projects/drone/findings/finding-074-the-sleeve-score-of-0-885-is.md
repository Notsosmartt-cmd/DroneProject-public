---
title: >-
  Finding 74: The sleeve score of 0.885 is as close as one photo of the shirt's sleeve is to the others
category: projects
tags: [drone, finding, audit]
node: finding
id: 74
number: 74
status: recorded
when: 2026-12-09 17:35
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The sleeve score of 0.885 is as close as one photo of the shirt's sleeve is to the others
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 74: The sleeve score of 0.885 is as close as one photo of the shirt's sleeve is to the others

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**The sleeve score of 0.885 is as close as one photo of the shirt's sleeve is to the others** (2026-12-09 17:35; `tools/audit/sleeve_photo_agreement.py`, output in `tools/audit/results/2026-12-09/sleeve_outline.txt`). Each of the six photographed sleeves (three photos, two sleeves), scored against the median of the other five with the same overlap score: 0.901, 0.827, 0.885, 0.887, 0.896, 0.883, mean 0.880. One of the six real sleeves would pass the 0.9 exit. Their width 5 cm below the seam runs from 21.4 to 34.8 cm, depending on how the armhole lay. The model scores 0.885 against the median of all six and 0.802-0.927 against single sleeves. Letting the sleeve lie closer to the arm round the elbow made the score worse (0.875-0.880): the 19.8 cm reading 25 cm down is one centimetre where the cut passes the elbow joint (17.7-17.9 on either side), not a thick arm. So the sleeve is at the limit of what this measure can tell, and no further shape change is supported by it. Whether step 6's exit is taken as met is the owner's call; the number 0.9 is not reached.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
