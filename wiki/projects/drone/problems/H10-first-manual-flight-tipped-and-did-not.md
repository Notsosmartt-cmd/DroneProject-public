---
title: >-
  H10: First manual flight tipped and did not sustain hover
category: projects
tags: [drone, problem, bench]
node: problem
id: H10
area: bench
status: dropped
track: hardware
sources:
  - "conversation"
  - "conversation:2026-12-12"
created: 2026-12-11T18:13:03Z
updated: 2026-12-12T19:22:00Z
summary: >-
  Flight 2 lifted, then lost throttle. Yaw remains open.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---


# H10: First manual flight tipped and did not sustain hover

## Problem and evidence

The owner reports a brief rise of a few inches, subsequent tipping, ground contact by some props, and failure to sustain hover on the first indoor manual attempt. The recorded motor imbalance and yaw are real command and sensor observations but cannot isolate a cause from ground contact. Motor positions and directions were checked during construction; correct CW and CCW props were subsequently obtained. Findings [[projects/drone/findings/finding-125-first-manual-flight-lifted-briefly-and|125]], [[projects/drone/findings/finding-126-first-flight-motor-commands-and-yaw|126]] and [[projects/drone/findings/finding-127-first-flight-battery-telemetry-showed-voltage|127]] contain the evidence and limitations.

## Fix

Unknown. With battery disconnected, inspect props after contact and check each fitted prop hand against the recorded corner and rotation; compare bare-motor movement by hand for scraping or binding. If direction or physical motor operation is uncertain, run individual low-speed QGroundControl actuator checks with all props removed. Use the existing charger photo comparison documented in finding 127; a fresh measurement is only needed to establish present cell voltages or for a more precise voltage-calibration test. Preserve known good settings and previous motor-direction checks; do not adjust gains or assign a cause based only on saturation while grounded. Weight distribution is not measured and the owner has no scale; do not require a weight measurement to continue diagnosis.

## Test and pass mark

Known-good props on matching motors and unobstructed motor motion; battery measurements reconciled; a controlled brief hover in a suitably open place after the checks, logging the outcome and any tendency to turn or tip. The cause remains open until evidence distinguishes the candidate explanations.

## Software review

The flight ULog used Generic Quadcopter (`SYS_AUTOSTART=4001`). The PX4 1.18.0 source has distinct 250 racer and Holybro QAV250 profiles with different gains and other defaults; this is a tuning lead, not a proven cause. The Holybro profile assumes a different configuration including four battery cells. Do not switch profiles or copy simulation gains without a backed-up, reviewed plan. `data/first-flight-review/px4-profile-comparison.md` compares the saved values.

The December 7 ESC calibration was reported complete while motor outputs were still disabled, so acceptance by the ESCs is unconfirmed. PX4 calibrates only mapped outputs and cannot confirm ESC acceptance; investigate ESC identity and calibration support before any props-off calibration. Source: https://docs.px4.io/v1.18/en/advanced_config/esc_calibration.

## ESC calibration attempt

After the owner confirmed all propellers removed, USB connected and the battery unplugged, QGroundControl actuator configuration showed the four assigned PWM outputs: AUX 1–4 map to Motors 4, 1, 2, 3, respectively. Two calibration attempts returned `ESC Calibration failed. Timeout waiting for battery`. During the second, the owner reports clicking Calibrate, seeing a prompt, then connecting the battery; they reported nothing happened. Beeps and motor motion were not separately confirmed. A later idle reading with battery connected was approximately 12.35 V and 0.14 A; this is not a recording of the transient during calibration.

The exact PX4 v1.18 source corresponding to the flight-log firmware commit (`src/modules/commander/esc_calibration.cpp`) sets maximum motor command, then waits up to 6 s for battery detection; after 1 s it can abort when measured current rises more than 1 A over its starting value. The abort is labeled `Timeout waiting for battery`; the cause of these failures remains unknown. It is not established that the ESCs accepted calibration. Ask the owner to disconnect the battery and keep props off; inspect motor response one at a time after power cycling before any further attempt. The ESC sticker `13/15` does not establish the model, firmware, rating, or calibration support.

After power cycling, the owner reports Motor 1 started and stopped correctly in the low-speed actuator test. This repeats part of the previous functional test and does not identify ESC model, establish calibration, or confirm all ESCs. Test sliders were disabled afterward. The owner asked that checks target ESC identification and calibration rather than repeat established motor mapping.

## Research update

[[references/drone-qav250-esc-identification-and-calibration|ESC identification and calibration research]] identifies plausible period 12 A and 20 A Lumenier models, neither confirmed; two AutoShot listings caution that factory endpoints may make calibration unnecessary. The exact firmware source reveals that the reported failure is triggered by PX4’s measured-current-rise guard; it is not proof the owner was too slow. The earlier 250-size simulation found generic gains oscillatory in an estimated model, a tuning hypothesis that does not establish real-aircraft gains.

On 2026-12-11, the same calibration error was reproduced during an intentional diagnostic with the flight battery left disconnected. PX4 internally reported disconnected-state current readings of 0.58 A and 2.77 A in separate samples, although no current could be drawn from that battery. The disconnected-state readings and firmware guard are a plausible source of false failures, but the earlier attempt was not captured and ESC endpoint acceptance remains unknown. No battery-monitor setting was changed during that earlier diagnostic. Details: [[references/drone-qav250-esc-identification-and-calibration|ESC research]].

On the later assisted attempt, a temporary disarmed-current override was used for the ESC calibration, QGroundControl displayed completion, and the owner heard beeps. The override was restored to 0 and read back; the message and beeps do not independently verify ESC endpoint storage. The owner then ran each of the four motors separately at the first low-speed slider notch and reported all spun with no noticeable behavior difference. All sliders were returned to the bottom and disabled. This is a low-speed response check, not a thrust, endpoint-storage, current-rating or high-speed test. See [[references/drone-qav250-esc-identification-and-calibration|ESC research]] for the setting and battery-report evidence.

Two new tests of the estimated simulation model held stable hover with QAV250 model gains; see [[projects/drone/findings/finding-134-estimated-qav250-model-held-a-steady|finding 134]]. This does not validate those gains for the physical aircraft or establish the first-flight root cause.

## Flight diagnosis research

The long log's 0.2 s sampled table has 100 Stabilized samples from +1 to +21.3 s: maximum throttle-stick travel 83.2%, three samples at or above 70%, and no sampled instant with all four normalized motor commands at or above 0.9. The later Altitude samples peaked at 89.1% stick. These are sampled controller inputs and commands while the aircraft was often touching the floor; brief unobserved peaks, thrust, actual RPM, and sustained hover throttle are not established. Neither insufficient total thrust nor pilot throttle is proven.

The actuator topic has 203 samples over 20.30 s in Stabilized while armed and before kill. Motor 2's normalized requested command was at least 0.99 for about 7.1 s; no other motor reached that threshold in those samples. Collective stick at or above 70% lasted about 0.60 s. This uses zero-order-hold timing and the normalized PX4 stick value, not measured motor RPM. The aircraft's floor contact and unaligned video prevent attributing this imbalance to a specific physical cause. Calculation and raw output: `data/first-flight-review/analyze_high_rate.py` and `data/first-flight-review/high-rate-analysis.txt`.

PX4 v1.18 guidance describes Stabilized as manual collective thrust with self-leveling but no altitude or position hold (https://docs.px4.io/v1.18/en/flight_modes_mc/manual_stabilized). Its advanced tuning guide says strong takeoff oscillations can indicate overly high P or D gains, while minimal control response suggests other tuning issues (https://docs.px4.io/v1.18/en/config_mc/pid_tuning_guide_multicopter). The actual first flight did not isolate a sustained free-air oscillation; simulation's stable alternate gains and generic-gain oscillation are a lead, not proof of a physical setting. Do not change airframe profiles wholesale; back up settings and retain the established motor geometry and 3S configuration when evaluating any proposed gain change.

For motor response, a props-off comparison of all four motors at the same known outputs would answer whether their startup and response differ; the earlier direction mapping and the user's correct prop placement are accepted, and a single motor spinning does not establish endpoint calibration or loaded thrust. PX4 describes disarmed/minimum checks (https://docs.px4.io/v1.18/en/config/actuators). Flight battery resting cell voltages agreed closely and did not prove its behavior under load (finding 127). A different QAV250 research aircraft used the same FX2206-13 motors and 5x3 two-blade props at 680 g; this shows a related combination can fly, not the thrust or weight of this build (https://www.diva-portal.org/smash/get/diva2%3A908582/FULLTEXT02.pdf).

## History

- 2026-12-12 — See [[projects/drone/plan/second-flight-checks|second-flight checks]] before retest.

- 2026-12-11: two props-off ESC calibration attempts reported failure; review and individual motor checks pending.
- 2026-12-11: owner confirmed the new propellers are correctly positioned; charger showed cells 4.117/4.118/4.119 V.
- 2026-12-11: opened after first flight review; owner reports ground contact and props feeling fine. Live QGC reports 12.39 V and charge state OK. See findings 125–127.
- 2026-12-15: the owner: no further flights by hand; the first hover is to be the automatic take-off (H12, after S28).

## Links

[[projects/drone/plan/work-order-hardware|Hardware work order]] · [[projects/drone/problems/problems|Problems index]].

After USB reconnection the flight battery was not detected and PX4 showed a spurious 2.58 A and 17.82 mAh accumulated. With the owner subsequently connecting the flight battery, it reported 11.489 V, 0.073 A, 50.4% remaining, 54.72 mAh accumulated and warning 0. The counter had accumulated while the battery was disconnected, so it does not reliably show pack usage; the voltage and percentage have not been independently validated at this time. The disarmed-current override was verified as 0 after the restart. See [[references/drone-qav250-esc-identification-and-calibration|ESC research]].

The original December 11 charger and battery photographs have been copied into the build-photo archive and linked from [[projects/drone/findings/finding-127-first-flight-battery-telemetry-showed-voltage|finding 127]]. Earlier photos establish close cell balance and approximate separately timed agreement with QGC at that time; they do not establish the present state of charge or loaded behavior. The owner should not be asked to repeat the historical reading.

## PWM output review after calibration

A read-only review on 2026-12-11 matched the first-flight `actuator_motors` and logged AUX `actuator_outputs` samples across 1–36.5 s, using the flight configuration AUX1–4 → motors 4, 1, 2, 3. During 223 motor samples with Motor 2 command at least 0.99, the most recent AUX3 output had a 1900 microsecond median and range 1700–1900 microseconds; timing and asynchronous sampling prevent treating each pair as simultaneous. Over the interval the mapped Motor 2 command and AUX3 output had correlation 0.951; all four mapped outputs showed positive command correlation. The configured output records therefore support that the high command reached the software output path, but are not an oscilloscope measurement, motor RPM or thrust measurement and cannot exclude ESC or mechanical underperformance. Floor contact and integrator response can also explain high commands. Reproducible script and results: `data/first-flight-review/analyze_pwm_mapping.py` and `data/first-flight-review/pwm-mapping-analysis.txt`. ^[inferred]

## Video and log alignment follow-up

The 60 fps video and log 7 have a plausible offset: video time is log time plus about 7.7 seconds, supported by audio power-off around video 44.3 s and the logged kill at +36.58 s, along with similar motor/audio and movement/gyro patterns. This supersedes the earlier unaligned review; the offset is approximate. Log 6's kill would predate the clip.

At video 23.5–33.3 s the craft appears nearly stationary on or very close to carpet, while PX4 reports neither landed nor maybe-landed. The roll integral rises to its configured +0.30 limit and Motor 2 remains near maximum. The logged firmware permits integral updates when not landed or maybe-landed: ground interaction and accumulated correction could explain part of the imbalance, but cannot establish its initiating cause. ^[inferred] Video 33.4–34.1 and 39.9–41.2 s shows tilts; image blur and perspective prevent identification of a particular stopped or contacting propeller. Timing, audio, frames, firmware logic, limitations and reproducible evidence: `data/first-flight-review/video-review/review.md`.

- 2026-12-18: dropped by the owner: the check for crash damage is taken off the list; the next flight is the automatic take-off ([[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]]).
