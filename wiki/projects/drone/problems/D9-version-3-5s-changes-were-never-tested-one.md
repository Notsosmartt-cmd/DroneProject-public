---
title: >-
  D9: Version 3.5's changes were never tested one at a time
category: projects
tags: [drone, problem, data]
node: problem
id: D9
area: data
status: done
track: software
sources:
  - "conversation"
created: 2026-12-11T00:47:16Z
updated: 2026-12-11T09:12:45Z
summary: >-
  Version 3.5's changes were never tested one at a time
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# D9: Version 3.5's changes were never tested one at a time

## Problem and evidence

Version 3.5 bundled 14 changes (its MANIFEST); the pilot scored below the version 3.3 pilot and version 3.2 cut to the same size (targets found at 2% wrong 0.51 against 0.68 and 0.67, finding 106), and only one cause is measured (near back views labelled can't tell). Which of the other rows helped, hurt or did nothing is unknown. Every still records what each row added (`cell` for the near band and the flown table, `cutoff`, `light`, `weather`, the person's `body` state and `worn` things, the print variant in `code`), so most rows can be taken out by recipe without rendering.

## Fix

Ablation by recipe on the pilot1 and val1 batches, five seeds at 192 px each (about 6 minutes a training): (a) without the near band; (b) without the flown-table stills; (c) near back views relabelled as version 3.3 labelled them (row 3's rule off); (d) without the cut-off people; (e) without the other prints' wearers; (f) without the body states. Each scored on the same tests as finding 106 and the distance report. A row that cannot be taken out by recipe (the level head, the light weights) is judged against the version 3.3 pilot only.

## Test and pass mark

A table of the 14 rows with each one's effect on targets found at 2% wrong, back views and the print look-alike; the next version keeps only rows with a measured gain.

## History

- 2026-12-10 19:50: found while answering the owner (why version 3.5 is worse; how to trace the 14 changes).
- 2026-12-11 04:12: done ([[projects/drone/findings/finding-118-version-3-5s-back-view-rule-is|finding 118]]): row 3 hurt, row 14 helps, rows 1, 2, 11 and 12-13 no difference on the still tests.
