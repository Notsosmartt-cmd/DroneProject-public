---
title: >-
  Finding 66: Every motion-capture-posed person has the head tipped back about 20 degrees
category: projects
tags: [drone, finding, audit]
node: finding
id: 66
number: 66
status: recorded
when: 2026-12-09 13:05-13:15
sources:
  - "local: wiki/synthesis/drone-audit-2026-12-08.md (split 2026-12-09)"
  - "local: tools/audit/results/"
created: 2026-12-10T04:11:15Z
updated: 2026-12-10T04:11:15Z
summary: >-
  Every motion-capture-posed person has the head tipped back about 20 degrees
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 66: Every motion-capture-posed person has the head tipped back about 20 degrees

*Section of the audit: I. Lock rule, render speed and the Pi (added 22:10 the same day).*

## What was found

**Every motion-capture-posed person has the head tipped back about 20 degrees** (2026-12-09 13:05-13:15; reported by the scene-copy session from its flight render, measured here with `sim/shirt_render/runs/audit/head_tilt_check.py`, 40 poses a kind). `Person.mocap` swings the three neck bones onto the clip's neck line, which is 10-20 degrees more upright than this skeleton's rest neck (rest -17 to -27 degrees, clips -4 to -11); the head bone keeps its rest attitude relative to the last neck bone, so it tips back: median +25 degrees standing, +21 walking, +18 turning, against +2.5 at rest. It is in every still and video-test clip since version 3 (motion-capture poses). In a scratch copy, letting the head keep its rest attitude relative to the chest brings it to +5 to +9 degrees. The classifier crops are torso-led, so the effect on scores is unknown; the fix goes into version 3.4 (it changes the generator, and version 3.3's pilot is rendering with the same fault as version 3.2, which keeps their comparison fair).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
- The audit it belongs to: [[synthesis/drone-audit-2026-12-08|project audit]]
