---
title: >-
  Finding 209: The old rendered tests and the real photos disagree about the same model
category: projects
tags: [drone, finding, audit]
node: finding
id: 209
number: 209
status: recorded
sources:
  - "sim/shirt_render/compare_rules.json"
  - "local: sim/shirt_render/runs/audit/scoreboard/*/compare_with_cls_v3.3_pilot1_192.json"
created: 2026-12-16T03:16:21Z
updated: 2026-12-16T03:16:21Z
summary: >-
  The old rendered tests and the real photos disagree about the same model
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 209: The old rendered tests and the real photos disagree about the same model

*Measured 2026-12-15, 22:05-22:20 EST, with `tools/audit/compare_versions.py` on saved models, five training runs each. Nothing trained.*

## What was found

Share of the wearer's crops found when 2% of other people's are accepted, 95% range in brackets. Fixed rendered tests: 409 crops of the wearer, 2,029 of others. Real photos: 963 and 3,739.

| Model | Fixed rendered tests | Change against version 3.3's pilot | Real photos | Change |
|---|---|---|---|---|
| Version 3.3 pilot | 76% (70-81) | | 50% (34-63) | |
| Version 3.5 pilot | 60% (51-67) | **-16 (-23 to -10): worse** | 49% (40-56) | -2 (-13 to 11) |
| Version 3.5 pilot without its back rule | 61% (52-69) | **-15 (-23 to -8): worse** | 64% (53-73) | **+14 (2 to 26)** |
| Version 3.2, full batch | 84% (79-88) | **+8 (3 to 13): better** | 63% (52-72) | +13 (0 to 26) |

- **One model is 15 points worse on the rendered tests and 14 better on the real photos.** A judge made of old renders alone can turn down a version that is better on real people.
- Version 3.2's model is the best or level with the best on both. It was trained on 949 stills with a usable crop against 359 (3.3), 416 (3.5) and 422 (3.6's pilot), so part of its lead is size. ^[inferred]
- By test set: version 3.5's models lose most on version 3.2's test (50% against 71% and 83%) and version 3.3's (53% against 68% and 77%), less on 3.1's (77% against 90% and 90%).

## What this does not show

- Why the two disagree. The old renders show the cloth darker than the real shirt ([[projects/drone/findings/finding-203-the-real-footage-shows-the-renders|finding 203]]), and version 3.6 moves away from that on purpose, so it may lose on them for that alone. ^[inferred]
- The real photos are two days, one wearer, 110 separate stretches: their range is about plus or minus 12 points.

## Leads to

The pass mark of version 3.6 is against version 3.3's pilot on the rendered tests alone, written before this was seen. The owner, 2026-12-15, after seeing this: it stays as it is. [[projects/drone/problems/D14-the-scoreboard-has-no-real-crops-labelled|D14]], [[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]].
