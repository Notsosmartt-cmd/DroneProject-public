---
title: >-
  Finding 212: Version 3.6's pilot fails its pass mark: 19 points under version 3.3 on the rendered tests
category: projects
tags: [drone, finding, audit]
node: finding
id: 212
number: 212
status: recorded
sources:
  - "local: sim/shirt_render/runs/audit/scoreboard/cls_v3.6_pilot1_192/compare_with_cls_v3.3_pilot1_192.json"
  - "tools/audit/where_lost.py"
created: 2026-12-16T05:05:08Z
updated: 2026-12-16T05:05:08Z
summary: >-
  Version 3.6's pilot fails its pass mark: 19 points under version 3.3 on the rendered tests
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 212: Version 3.6's pilot fails its pass mark: 19 points under version 3.3 on the rendered tests

*Measured 2026-12-15 23:17 to 2026-12-16 00:20 EST. Five training runs each at 192 px, `tools/audit/compare_versions.py`, `tools/audit/where_lost.py`. The pass mark was written before training.*

## What was found

Share of the wearer's crops found when 2% of other people's are accepted, 95% range in brackets.

| Model | Training stills | Rendered tests | Real photos |
|---|---|---|---|
| Version 3.2 cut to the same size (`cls_v3.2_a_s422`) | 422 | 78% (70-83) | 64% (54-72) |
| Version 3.3 pilot | 359 | 76% (70-81) | 50% (34-63) |
| Version 3.5 pilot | 416 | 60% (51-67) | 49% (40-56) |
| **Version 3.6 pilot** | 422 | **57% (50-65)** | 61% (52-68) |

- **Against version 3.3's pilot: -19 points (-26 to -12). Failed** (the mark: +7).
- Against version 3.2 at the same size: -20 (-27 to -12) on the renders, -4 (-10 to 5) on the real photos.
- Against version 3.5's pilot: -3 (-9 to 6) on the renders, a close call; **+12 (6 to 19) on the real photos**.

**Where it loses** (rendered tests, found by version 3.2 at the same size, 3.3, 3.5, 3.6):

| Group | Crops | 3.2 | 3.3 | 3.5 | 3.6 |
|---|---|---|---|---|---|
| Front | 161 | 94% | 91% | 87% | 73% |
| Side | 164 | 80% | 78% | 58% | 58% |
| Back | 84 | 42% | 43% | 13% | 25% |
| 4-7 m | 32 | 84% | 84% | 61% | 74% |
| 7-11 m | 101 | 88% | 87% | 71% | 72% |
| over 11 m | 276 | 73% | 71% | 56% | 50% |

- Version 3.6's training targets are much nearer: 6.8 m in the middle against 12.4 to 13.5 m in the others. Two thirds of the test is over 11 m. A main cause, not shown by itself. ^[inferred]
- It loses at every distance and most on front views, so distance is not all of it.
- People in another print are 64% of its wrong accepts and 73% of version 3.5's, against 42% and 52% for 3.2 and 3.3. More of them in training did not help: they are 7 to 8% of the "not target" crops in versions 3.2 and 3.3, 11% in 3.5, 18% in 3.6.

**One improvement taken out or changed** (five runs each, against version 3.6's pilot; none reaches a verdict):

| Training set | Rendered tests | Real photos |
|---|---|---|
| Without the tall pictures (row 6; half the stills go) | -8 (-16 to 0) | -9 (-18 to -2) |
| Without the stills with somebody placed beside the wearer (row 8) | +2 (-4 to 8) | +2 (-7 to 10) |
| Without the people a thing covers (row 9) | +4 (-2 to 11) | -1 (-9 to 5) |
| The 30 px back rule for the wearer only (row 2) | +3 (-4 to 9) | +3 (-5 to 9) |

None of them explains 19 points. Left as suspects, not separated here: the nearer camera places (rows 1 and 3), the cloth's new look (row 7), and what version 3.5 already changed, since it lost 16 points before any of this.

## What this does not show

- Close range: the fixed tests hold almost nothing nearer than 4 m, the follow is at 2.5 m, and version 3.6's own near test has 11 firm targets there.
- At the same number of stills version 3.2 has more target crops (208 against 139).
- One cut of version 3.2. Trained on a PC whose memory is in doubt ([[projects/drone/problems/S9-programs-crash-on-this-pc-under-load|S9]]).

## Leads to

[[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]]: no full batch of version 3.6 as it is.
