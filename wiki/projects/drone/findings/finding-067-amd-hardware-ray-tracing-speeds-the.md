---
title: >-
  Finding 67: AMD hardware ray tracing speeds the AMD card up 10-35% in tree places and is no further from the RTX card's images than plain HIP
category: projects
tags: [drone, finding, audit]
node: finding
id: 67
number: 67
status: recorded
when: 2026-12-09 13:26-13:50, `sim/shirt_render/hiprt_test.sh`
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  AMD hardware ray tracing speeds the AMD card up 10-35% in tree places and is no further from the RTX card's images than plain HIP
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 67: AMD hardware ray tracing speeds the AMD card up 10-35% in tree places and is no further from the RTX card's images than plain HIP

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**AMD hardware ray tracing speeds the AMD card up 10-35% in tree places and is no further from the RTX card's images than plain HIP** (2026-12-09 13:26-13:50, `sim/shirt_render/hiprt_test.sh`). Woodland 21.3 s a still against 27.9-33.6, Pine Ridge 12.0 against 15.9-21.0, test woodland 22.0 against 24.1; label counts within 2-3 px. Against the RTX card's render of the same woodland stills: plain HIP 29.3-41.8 dB, HIP-RT 31.4-41.8 dB (two plain runs: 53-75 dB). So the cards differ in foliage either way, under the 45 dB near-identical mark, and AMD-rendered tree stills must stay inside one version with the card recorded (finding 62's 48-51 dB was the lawn only). The queue's AMD process now uses HIP-RT.

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
