---
title: >-
  Finding 58: The plain look-alike's accepts in version 3.2 are not a label-scaling fault
category: projects
tags: [drone, finding, audit]
node: finding
id: 58
number: 58
status: recorded
when: 2026-12-09 08:22-08:31
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The plain look-alike's accepts in version 3.2 are not a label-scaling fault
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 58: The plain look-alike's accepts in version 3.2 are not a label-scaling fault

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**The plain look-alike's accepts in version 3.2 are not a label-scaling fault** (2026-12-09 08:22-08:31). The accepted plain same-cloth crops are mostly side views (19% of side views, 6% of fronts), several 20-30 m away. The label rule counts pixels after scaling a box to the 128 px crop, and 52% of batch `a`'s boxes are smaller than that, so their counts were inflated. A recipe that relabels train and val as if counts were capped at the pixels rendered (`cls_v3.2_a_native`, five seeds) gave plain look-alike accepts 10.4% (4.1-16.3%) against 12.2%, inside the spread between seeds, and found fewer targets (73.5% against 84.2%). Not adopted; the option stays in `prepare_v3.py` (`native_pixels`, off). From the side at a distance the sleeve lettering is the only difference and the 128 px input loses it; the 192 px input (35) cut back-view errors in every seed and is the next thing to try on this version. Saved: `results/2026-12-09/native_pixels_relabel.txt`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 58 | Version 3.2 relabelled with capped pixel counts, five seeds | plain same cloth accepted 10.4% (against 12.2%); targets found 73.5% (against 84.2%) | 2026-12-09 08:22-08:31 | `results/2026-12-09/native_pixels_relabel.txt` | finding 54 |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
