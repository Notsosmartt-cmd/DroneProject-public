---
title: >-
  Finding 106: Version 3.5's pilot loses targets to can't-tell near backs
category: projects
tags: [drone, finding, audit]
node: finding
id: 106
number: 106
status: recorded
sources:
  - "conversation"
created: 2026-12-10T18:23:07Z
updated: 2026-12-10T18:23:07Z
summary: >-
  Version 3.5's pilot loses targets to can't-tell near backs
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 106: Version 3.5's pilot loses targets to can't-tell near backs

## What was found

The version 3.5 pilot (630 stills, trained alone at 192 px, five seeds) scores below the version 3.3 pilot of the same size on every older test: targets found at 2% wrong 0.51 against 0.68 on the version 3.2 test, 0.54 against 0.65 on the version 3.3 pilot test; the look-alike with another print accepted 70% against 31%; target backs accepted in the reference clips 16% against 40%.

The near band worked as drawn: 25% of the wearer's crops (99 of 392) are 2-4 m from the camera, against none in the version 3.3 pilot. But most are back views, and the back-view rule (80 px of readable print for a firm label, problem C2) labels them "can't tell". Training crops by label: 110 target / 578 not target / 470 can't tell, against 179 / 639 / 139 in the version 3.3 pilot. At 3-6 m the model calls the wearer "can't tell" 65-71% of the time. The validation batch holds 14 targets, and the threshold spread over five seeds is 0.03-0.11.

Call: the pilot does not help; no full batch of version 3.5 as it stands. Rows 1 (near band), 3 (back-view rule) and 5 (validation batch) interact; a change to them is a new version, the owner's decision.

## Record

- 2026-12-10 13:05-13:22, NVIDIA lane: training `cls_v3.5_pilot1_192` and `cls_v3.5_pilot1_hue06_192` (the hue setting changed nothing that shows here), scoreboard, operating points, slices, distance report.
- `tools/audit/results/2026-12-10/distance_v35pilot.txt`, `tools/audit/results/2026-12-10/slice_scores_v35pilot_192.txt`; the scoreboard and operating points in the MANIFEST's "Pilot results" (`sim/shirt_render/synthetic_data/v3.5_2026-12-09_near_follow_bundle/MANIFEST.md`).
- The classifier is flown in Gazebo in round R021.

## Leads to

[[projects/drone/problems/D1-the-next-data-version-3-5-is-not|D1]] (what the next version changes), [[projects/drone/problems/C2-back-views-need-80-px-of-readable|C2]] (the back-view rule at near range), [[projects/drone/problems/C3-a-validation-batch-from-runs-of-its|C3]] (14 validation targets), [[projects/drone/problems/C13-near-views-for-the-follow-goal|C13]] (near views: built, measured), [[projects/drone/problems/C22-a-blue-long-sleeve-with-another-print|C22]] (worse, not better).
