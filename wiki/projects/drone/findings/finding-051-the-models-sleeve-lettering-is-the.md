---
title: >-
  Finding 51: The model's sleeve lettering is the right height but a fifth too short along the sleeve
category: projects
tags: [drone, finding, audit]
node: finding
id: 51
number: 51
status: recorded
when: 23:00-23:04
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  The model's sleeve lettering is the right height but a fifth too short along the sleeve
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 51: The model's sleeve lettering is the right height but a fifth too short along the sleeve

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**The model's sleeve lettering is the right height but a fifth too short along the sleeve** (23:00-23:04). `sim/shirt_render/shirt_lettering.py` reads where the lettering sits in the sleeve textures and compares the flat-lay photos' sleeve (seam to cuff 51-52 cm, flat widths from `shirt_outline.py`) with the model laid flat (`shirt_profile.py`, 1.70 m body). Real: lettering 11-41 cm from the seam, 29.4-29.8 cm long, 13.5-15.2 cm round the arm. Model: 9-33 cm from its seam, 23.9-24.0 cm long (0.80-0.82 of real), height 0.98-0.99 of real. The cause: `people.py` spreads the texture's seam-to-cuff rows from 15% of the way down the arm to the wrist (42 cm on this body), while the outline fit lines the real seam up with the shoulder joint and the cuff with the sleeve's end (52 cm). Spread that way, length, start and end are within 1% and height within 3%: step 6's lettering exit is met by that change, which waits for version 3.3 (it changes the generator). The sleeve outline overlap is 0.877 against the 0.9 exit, mostly from the model's narrow sleeve 5 cm below the seam (14.6 cm flat against 24.2). Saved: `shirt_lettering.txt`.

## Record

| No. | Finding | Figure | Measured | Saved output | Judged against |
|---|---|---|---|---|---|
| 51 | Sleeve lettering, model against the flat-lay photos | length 0.80-0.82 of real, height 0.98-0.99; aligned rows 0.99-1.01 and 1.02-1.03; sleeve outline overlap 0.877 | 23:00-23:04 | `shirt_lettering.txt` | roadmap step 6's exit (5%, overlap 0.9) |

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
