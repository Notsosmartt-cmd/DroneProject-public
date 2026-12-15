---
title: >-
  Finding 188: Live battery estimate exceeded configured capacity
category: projects
tags: [drone, finding, audit]
node: finding
id: 188
number: 188
status: recorded
sources:
  - "conversation"
created: 2026-12-14T04:45:03Z
updated: 2026-12-14T04:45:03Z
summary: >-
  Live battery estimate exceeded configured capacity
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-14
---

# Finding 188: Live battery estimate exceeded configured capacity

## What was found

## Record

## Leads to

2026-12-13 around 23:44 EST. User connected battery, disarmed. QGroundControl displayed 0%, Emergency, 12.40 V, 2216 mAh consumed, one second remaining. MAVLink Inspector BATTERY_STATUS reported 12399 mV, current_battery 6 (0.06 A), current_consumed 2216 mAh. Battery configured 1800 mAh. PX4 v1.18 battery.cpp clamps current-based state of charge at zero when accumulated discharge exceeds configured capacity, explaining the reported zero in this state. History and accuracy of accumulated current are unverified. Previously documented false current when disconnected is a possible contributor, not proven. Live voltage is pack measurement, calibration unverified, and individual cells are not available. Emergency warning remains active. No settings changed, no reset or flight performed. Previously applied BAT1_V_FILT 0.20 s persisted after reboot per [[projects/drone/findings/finding-186-voltage-filter-and-barometer-reference-applied|finding 186]].

2026-12-13 approximately 23:48 EST. At user request used QGC Parameters > Tools > Reboot Vehicle while disarmed and battery connected. On reconnection battery status OK, 12.36 V, 100%, 0 mAh consumed. The Pixhawk restart reset the accumulated estimator count, no battery parameters or failsafe thresholds changed. This resolves the present emergency status but does not verify actual capacity, individual cells, current calibration, or prevent recurrence. QGC still showed Not Ready and Hold following restart, so readiness and intended mode remain to be checked. Flight mode setup previously showed channel 6 low slot 1 Stabilized, center slot 4 Altitude, high slot 6 Position. The physical up/down mapping of the end positions was not documented. See [[projects/drone/findings/finding-181-phase-2-calibration-session-and-live|radio checks]].
