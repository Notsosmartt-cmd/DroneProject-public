---
title: >-
  Finding 179: The recorded look-alike takeover survives explicit association checks
category: projects
tags: [drone, finding, audit]
node: finding
id: 179
number: 179
status: recorded
when: 2026-12-12
sources:
  - "conversation"
created: 2026-12-13T04:53:15Z
updated: 2026-12-13T04:53:15Z
summary: >-
  The recorded look-alike takeover survives explicit association checks
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-13
---

# Finding 179: The recorded look-alike takeover survives explicit association checks

## What was found

The saved R028 print look-alike set contains one sustained wrong-person lock among five attempts. The stricter box association assigns 6.976 s to `crosser_green` in the first run, from the takeover at controller time 41.510 s through the drop at 48.486 s. At takeover, the track had IoU 0.530 with the crosser and 0.150 with the target. The result persists when the competing-box margin doubles from 0.10 to 0.20. The legacy whole-run scorer reports 7.1 s and includes a brief earlier interval. The four other active windows have no verified wrong-person time with the stricter scorer.

The first attempt also has 0.537 s of active time with a lock whose track was unobserved and 3.039 s without a lock. In a single-actor R035 portrait control, active time was 45.652 s target, 1.642 s unmatched and 12.706 s unobserved lock. These durations distinguish a held identity from a track that currently matches a visible observation.

## Record

[[projects/drone/rounds/R040-audit-recorded-moving-camera-look-alike-identity|R040]] read the five vision and control pairs in WSL `/home/user/node_logs/phase6_grass_trees_20261211_0423`. `sim/flights/s25_r028_identity/` holds the frame trace, input hashes, score and limits. The repeat, doubled-margin and portrait control reports use separate folders. These saved moving-camera logs contain projected boxes. The RGB-paired semantic masks from the fixed-camera fixtures were captured separately.

## Leads to

Use the association trace alongside the legacy scores in the next matching moving-camera baseline. The result verifies the recorded event. It does not establish that a current controller repeats the takeover.
