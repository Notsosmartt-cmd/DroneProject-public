---
title: >-
  Finding 211: At equal size version 3.2 ties with 3.3 on renders but finds more of the wearer in the real photos
category: projects
tags: [drone, finding, audit]
node: finding
id: 211
number: 211
status: recorded
sources:
  - "local: sim/shirt_render/runs/audit/scoreboard/cls_v3.2_a_share_192/compare_with_cls_v3.3_pilot1_192.json"
created: 2026-12-16T03:44:30Z
updated: 2026-12-16T03:44:30Z
summary: >-
  At equal size version 3.2 ties with 3.3 on renders but finds more of the wearer in the real photos
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 211: At equal size version 3.2 ties with 3.3 on renders but finds more of the wearer in the real photos

*Measured 2026-12-15, 22:41-22:44 EST, with `tools/audit/compare_versions.py`; models trained on 2026-12-09, five runs each.*

## What was found

Share of the wearer's crops found when 2% of other people's are accepted, 95% range in brackets.

| Model | Training stills | Rendered tests | Real photos |
|---|---|---|---|
| Version 3.3 pilot | 359 | 76% (70-81) | 50% (34-63) |
| Version 3.2, cut to pilot size | 355 | 74% (68-80) | 69% (59-76) |
| Change | | -2 (-7 to 4): not proven | **+18 (7 to 30)** |
| Version 3.2, full batch | 949 | 84% (79-88) | 63% (52-72) |

- On the rendered tests version 3.2's lead is its size: cut to 355 stills it is level with version 3.3.
- On the real photos size does not explain it: the small cut does as well as the full batch (their ranges overlap) and better than version 3.3's pilot.

## What this does not show

- What in version 3.3 costs real photos (body states, worn things, body shapes and the sleeve lettering all changed at once).
- The real photos decide nothing in the comparison rules. One cut of version 3.2 was trained; another draw of stills could differ.
- The comparison ran on a PC whose memory is in doubt ([[projects/drone/problems/S9-programs-crash-on-this-pc-under-load|S9]]).

## Leads to

[[projects/drone/findings/finding-209-the-old-rendered-tests-and-the|Finding 209]]. A second cut, at version 3.6's pilot size (422 stills), is queued: `cls_v3.2_a_s422`.
