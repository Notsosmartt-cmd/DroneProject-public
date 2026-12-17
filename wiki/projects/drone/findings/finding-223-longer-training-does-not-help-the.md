---
title: >-
  Finding 223: Longer training does not help the shirt check, averaging several runs does on the real photos
category: projects
tags: [drone, finding, audit]
node: finding
id: 223
number: 223
status: recorded
sources:
  - "conversation"
created: 2026-12-17T00:40:06Z
updated: 2026-12-17T00:40:06Z
summary: >-
  Longer training does not help the shirt check, averaging several runs does on the real photos
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 223: Longer training does not help the shirt check, averaging several runs does on the real photos

## What was found

The owner's question of 2026-12-16: more epochs, or more random starts? The rule was written before the first run (`tools/chain_epochs.sh`): another length replaces 25 epochs only if it finds more on the fixed rendered tests with the range clear of zero and does not find less on the real photos. Five runs a side, 192 px, wearer found at 2% of others accepted.

| Against 25 epochs, patience 8 | Fixed rendered tests | Real photos |
|---|---|---|
| 12 epochs | +0.7 (-4 to 4) | +3.7 (-1 to 8) |
| 25, no early stop | 0.0 (-2 to 3) | -0.5 (-5 to 4) |
| 50 | +0.7 (-3 to 3) | -0.2 (-7 to 6) |
| 50, patience 15 | +0.4 (-3 to 3) | +1.1 (-6 to 7) |
| 100 | +0.5 (-2 to 3) | -2.0 (-9 to 4) |
| all version 3.6.2 stills, 25, no early stop | 0.0 (-3 to 3) | 0.0 (-4 to 4) |
| all version 3.6.2 stills, 50 | +0.1 (-3 to 3) | +1.9 (-4 to 8) |

**No length is better: 25 epochs with patience 8 stay.** The data, not the length, sets the result.

**Several starts do help, once their weights are averaged into one model** (four of the five runs each time; costs the Pi nothing):

| Average of four against single runs | Fixed rendered tests | Real photos |
|---|---|---|
| base | +0.3 (-2 to 3) | +5.2 (1 to 10) |
| all version 3.6.2 stills | +2.3 (0 to 6) | **+10.7 (5 to 15)** |
| version 3.2 | +2.7 (0 to 5) | +4.8 (-2 to 11) |
| base, 50 epochs | +2.3 (-1 to 5) | +1.7 (-3 to 6) |
| all, 50 epochs | +2.7 (0 to 6) | +7.9 (1 to 13) |

The fixed-test gains are small and not proven by the project's own bar. Every entry points up, so the average is the model to make from any version. It is not a reason to change the model on the drone: through the whole chain on the real clips today's model is still best ([[projects/drone/findings/finding-220-version-3-6-passes-its-marks-on|finding 220]]).

## Record

`sim/shirt_render/runs/audit/scoreboard/cls_p_*`; `tools/chain_epochs.sh`, `tools/audit/soup.py`, `tools/audit/compare_versions.py`. Finished 2026-12-16, 19:30.

## Leads to

[[projects/drone/plan/data-version-process|how a data version is made and judged]]
