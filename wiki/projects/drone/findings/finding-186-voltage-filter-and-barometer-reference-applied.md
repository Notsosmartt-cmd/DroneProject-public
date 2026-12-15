---
title: >-
  Finding 186: Voltage filter and barometer reference applied and verified
category: projects
tags: [drone, finding, audit]
node: finding
id: 186
number: 186
status: recorded
sources:
  - "conversation"
created: 2026-12-14T03:51:28Z
updated: 2026-12-14T03:51:28Z
summary: >-
  Voltage filter and barometer reference applied and verified
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-14
---

# Finding 186: Voltage filter and barometer reference applied and verified

## What was found

## Record

## Leads to

2026-12-13 22:51 EST. Pixhawk PX4 heartbeat confirmed disarmed. Fresh full 1,207-parameter backup in `data/pixhawk-altitude-2026-12-13/before.json`, values and MAVLink types included. MAVLink acknowledged BAT1_V_FILT 0 to 0.20 s and EKF2_HGT_REF 1 GPS to 0 barometer. Reboot commanded and post-reboot direct parameter reads confirmed both. Evidence `data/pixhawk-altitude-2026-12-13/post-reboot-read.json`. Post-reboot full download timed out and was incomplete, so no full post-change diff is claimed. No other settings deliberately changed. Previous tilt setting evidence and rollback are in [[projects/drone/findings/finding-184-gps-height-reset-and-voltage-filter|sensor audit]].

Voltage filtering slows detection of brief dips. Stationary height observation across GPS acquisition remains untested. Altitude mode does not hold horizontal position. Use [[projects/drone/findings/finding-185-cross-flight-gazebo-model-and-altitude|simulation review]] for drift and model limitations.
