---
title: >-
  Finding 105: The Pi-speed follow holds when no render runs
category: projects
tags: [drone, finding, audit]
node: finding
id: 105
number: 105
status: recorded
sources:
  - "conversation"
created: 2026-12-10T16:24:35Z
updated: 2026-12-10T16:24:35Z
summary: >-
  The Pi-speed follow holds when no render runs
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 105: The Pi-speed follow holds when no render runs

## What was found

The 2.5 m follow with the adopted stack at the Pi's speed failed 0 of 3 (lost after 23-65 s, one 2.4 s wrong follow) while the version 3.5 pilot render ran beside it, and lasted 3 of 3 (103-131 s on target, no wrong follow, in band 79-80%) when flown again with nothing heavy running. Under the render the node's frame latency rose (median 76-85 ms, p95 up to 283 ms, read during r020). A Gazebo flight that judges timing or the lock must not share the PC with a render; the two lanes in `tools/heavy_guard.py` keep one Gazebo round beside one NVIDIA job, so a Pi-speed set flown beside a render is marked as such and flown again if it fails.

## Record

- 2026-12-10 09:04-09:12, round r020, beside the pilot render: `tools/audit/results/2026-12-10/chain_r020/`
- 2026-12-10 11:03-11:24, round r020b, no render: `tools/audit/results/2026-12-10/chain_r020b/`
- Round: [[projects/drone/rounds/R020-the-pi-speed-follow-with-and-without|R020]]

## Leads to

Pi-speed and timing sets go first in a Gazebo round, or wait for a gap in the NVIDIA lane. The version 3.5 flight (r021) includes `fol_r25_v35_pi`; its result is read with this in mind.
