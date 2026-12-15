---
title: >-
  C23: Near camera places are measured to the group, so the wearer ends up farther than drawn
category: projects
tags: [drone, problem, data-candidate]
node: problem
id: C23
area: data-candidate
status: waiting
lane: a data version
track: software
blocked_by: "the version 3.5 pilot's distance report"
sources:
  - "local: sim/shirt_render/runs/speed/v35smoke/"
created: 2026-12-10T13:48:04Z
updated: 2026-12-10T13:48:04Z
summary: >-
  The near band and the flown places measure the camera's distance to the group's middle; the wearer then stands 3.3-4.8 m away in stills meant to be 2.5-3 m. Draw the distance to the lead person in the next version.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# C23: Near camera places are measured to the group, so the wearer ends up farther than drawn

**Status:** waiting · **Who:** software (an agent can close it); waits for the version 3.5 pilot's distance report · **Area:** data candidate · **Proposed for:** the next data version

## Candidate

In the near band and the flown places, draw the camera's distance to the lead person (the wearer when present), not to the middle of the group (`env_render.py` `find_view` and `place`), so a still meant to be 2.5-3 m away is.

## Evidence

The version 3.5 smoke test (2026-12-10): stills drawn from the flown 2.5-3 m cell put the wearer 3.3-4.8 m from the camera, because people stand up to about a metre around the group's middle (`place`: spread up to 0.45 x the distance sideways). The follow spends 56% of its time 2-3 m away (`flown_v35.json`).

## Tested so far

Not changed: the version 3.5 pilot was already rendering. Its distance report (`tools/audit/distance_report.py v3.5/pilot1`) shows how many wearer crops land at 2-4 m; if too few, this goes in the next version.

## History

- Opened 2026-12-10 from the owner's question about camera distance in the data.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · the page it belongs to: [[projects/drone/plan/data-camera-distance|camera distance in the training data]]
