---
title: >-
  Finding 68: Gazebo draws on the AMD card, so AMD renders share the simulator's card
category: projects
tags: [drone, finding, audit]
node: finding
id: 68
number: 68
status: recorded
when: 2026-12-09 13:16
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Gazebo draws on the AMD card, so AMD renders share the simulator's card
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 68: Gazebo draws on the AMD card, so AMD renders share the simulator's card

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**Gazebo draws on the AMD card, so AMD renders share the simulator's card** (2026-12-09 13:16). `run_sim.sh` and the other launchers pick AMD; the last run's `ogre2.log` names the RX 6700 XT. Findings 62 and 65 and the morning's messages assumed the simulator was on the RTX card. A Gazebo server crashed in the card's driver about 10:10-10:40 while an AMD render process ran. `render_queue.py` now starts no AMD render while a `gz sim` runs; three doc lines that named NVIDIA were corrected. ZLUDA was read up on and not pursued (`docs/RENDER_SPEED_PLAN.md`).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
