---
title: >-
  Finding 206: Fitted to six flights, the simulated drone gives the push of the two it never saw
category: projects
tags: [drone, finding, audit]
node: finding
id: 206
number: 206
status: recorded
sources:
  - "data/flight-review-2026-12-15/crossflight.txt"
  - "sim/gazebo/variants/qav250_logs/RECORD.json"
created: 2026-12-16T00:13:10Z
updated: 2026-12-16T00:13:10Z
summary: >-
  Fitted to six flights, the simulated drone gives the push of the two it never saw
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-16
---

# Finding 206: Fitted to six flights, the simulated drone gives the push of the two it never saw

*Measured 2026-12-15, 17:00-18:50 EST, from the saved logs of flights 13 to 34 and 11 simulated hovers. No flight.*

## What was found

**The law.** Push per kilogram = 0.02259 x command squared x volts to the power 3.02, tilted 10.4 degrees forward; a battery of 64 milliohm. One flight left out at a time, it is 0.49 m/s2 off on average (rms).

**Flights it never saw.** Fitted without flights 30 and 34 and given their motor commands and volts:

| Flight | Push off by (rms) | Hover command, law | Hover command, logged |
|---|---|---|---|
| 30 | 0.67 m/s2 | 0.519 | 0.533 |
| 34 | 0.32 m/s2 | 0.624 | 0.619 |

The mark was 1.0 m/s2. With the push following the volts squared, as finding 190 first had it, flight 34 was 1.05 off: a narrow miss, and the reason for the freer law.

**The simulated drone** (`sim/gazebo/variants/qav250_logs/`), automatic take-off to 1.5 m and 30 s of hover:

| Volts | Hover command, simulated | The new law | The numbers S7 asked for |
|---|---|---|---|
| 12.0 | 0.487 | 0.487 | 0.52 |
| 11.5 | 0.519 | 0.519 | |
| 11.0 | 0.555 | 0.555 | 0.56 |
| 10.2 | 0.622 | 0.623 | 0.61 |

- It matches the new law at every voltage. Against the numbers written on S7's page, which came from the volts-squared law, it is within 5% at 11.0 and 10.2 V and **6% low at 12.0 V**. No flight was logged above about 11.7 V with the motors running, so the logs cannot say which is right there.
- With the sagging battery (12.4 V to start) it hovered at a command of 0.52 and held 1.44 to 1.51 m; the changing voltage moved it by no more than 7 cm in all.
- It hovers 10.3 degrees nose-up, as the real drone must.

**Turning response.** With the Pixhawk's own rate gains the model as built shakes: 96 degrees a second in roll. At 0.6 and 0.3 of that response it hovers with 0.3. The real drone does not shake on these gains, so the truth is nearer 0.6 or less. ^[inferred]

## What this does not show

- The mass (0.73 kg) is still an estimate; the law is per kilogram, so the hover and the climb do not depend on it.
- Extra lift near the floor is not in the model. Flight 34's own stick movements lifted the real drone but not this one ([[projects/drone/findings/finding-207-with-the-barometer-as-height-reference|finding 207]]).

## Record

`tools/flight_model/fit.py` (`--hold-out 30,34`), `hover_test.py`, `voltage.py`; `RECORD.json` and `held_out_check.json` beside the model; flights in `sim/flights/flight_model/s7/` and `s27/` (local). The first three runs called real gains in `s7/` flew the simulator's own gains by mistake (the settings were overwritten at the start); the runs in `s27/` are the right ones, read back from the log.

## Leads to

[[projects/drone/problems/S7-the-qav250-model-is-built-from-estimates|S7]] done; [[projects/drone/problems/S27-the-simulated-barometer-has-none-of-the|S27]] and [[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]] fly this drone.
