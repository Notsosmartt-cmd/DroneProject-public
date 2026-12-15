---
title: >-
  QAV250 ESC identification and calibration evidence
category: references
tags: [drone, esc, pixhawk, research]
sources:
  - "local: wiki/projects/drone/build-photos/2026-11-21_184305_pdb-underside-esc-labels.jpg"
  - "local: data/first-flight-review/log_7_2026-12-11-12-46-18.ulg"
  - "https://www.diva-portal.org/smash/get/diva2%3A908582/FULLTEXT02.pdf"
  - "https://www.getfpv.com/lumenier-12a-esc-w-simonk-autoshot-2-4s-n-fet.html"
  - "https://www.getfpv.com/lumenier-mini-20a-esc-w-simonk-autoshot-5v-1a-bec-2-4s.html"
created: 2026-12-11T19:00:00Z
updated: 2026-12-11T19:00:00Z
summary: >-
  Evidence for possible ESC families, PX4 calibration failure behavior and test limits on the used QAV250.
provenance:
  extracted: 0.7
  inferred: 0.2
  ambiguous: 0.1
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-11
---

# QAV250 ESC identification and calibration evidence

## Actual aircraft

The owner-provided underside photos show four green ESC boards with 13/15 stickers under a white Lumenier QAV250 PDB v1.1. The sticker is not a verified ESC model or amp rating. The used seller's listing did not identify ESC make, firmware, or rating. Owner reports the correct CW and CCW propellers are in place and previously checked motor direction. Do not equate this build with the different Holybro QAV250 kit.

The first-flight ULog records PWM AUX1–4 at 400 Hz, disarmed 1000 us, minimum 1100 us and maximum 1900 us, motor assignments 4, 1, 2, 3. This proves what the Pixhawk was configured to output, not what each ESC supports or stores, its RPM, or its thrust.

## Plausible historical counterparts, not identifications

- A 2016 Saab thesis uses the same QAV250 and FX2206-13 2000 KV motors with Lumenier Mini 20A ESCs, 5x3 two-blade props and different electronics. It does not identify this secondhand aircraft. The already saved local `FULLTEXT02.pdf` is the thesis. Source read: https://www.diva-portal.org/smash/get/diva2%3A908582/FULLTEXT02.pdf (chapter 2).
- A 2014 build list pairs the same motors and frame with Lumenier 12 A SimonK ESCs, demonstrating another plausible family. Search-result extract: https://www.sweclockers.com/forum/trad/1124590-sommarens-hobby-rc-flygplan?p=16 .
- Lumenier's separate 12 A AutoShot product, not identified as this ESC, lists 12 A continuous, 22 A/10 s, 2–4S, preconfigured 1060–1860 us endpoints and says calibration is unnecessary. https://www.getfpv.com/lumenier-12a-esc-w-simonk-autoshot-2-4s-n-fet.html (read).
- Lumenier's separate Mini 20 A AutoShot product, also unverified, lists 20 A continuous, 30 A/10 s, 2–4S, 1060–1860 us factory endpoints and says calibration is not necessary or recommended. https://www.getfpv.com/lumenier-mini-20a-esc-w-simonk-autoshot-5v-1a-bec-2-4s.html (read).
- Other period builds used other ESCs, e.g. KISS 18 A or BLHeli. Do not infer an exact rating, 4S compatibility, calibration support, endpoints, or firmware from similarities; do not copy the example endpoint numbers.

## Failure diagnosis

The user reported a correctly sequenced second calibration attempt failed; an idle battery-connected reading afterward was about 12.35 V and 0.14 A, not a capture of the transition. The installed firmware commit from the ULog matches the local PX4 source commit `935addf1d6bec6e955b155494a52e7eb4b750eb3`. In `src/modules/commander/esc_calibration.cpp`, the only `calibration_failed` path in the procedure fires when, after one second, reported current exceeds its initial value by more than 1 A; it reports `Timeout waiting for battery`. After six seconds without a detected battery, the code instead continues on a timing basis. Therefore the reported failure indicates the PX4 current-rise guard fired in this source version, not proof the user connected too slowly or that an ESC rejected calibration. The sampled current baseline and transient are not yet available; either real behavior or a sensor reading could contribute. See https://github.com/PX4/PX4-Autopilot/blob/935addf1d6bec6e955b155494a52e7eb4b750eb3/src/modules/commander/esc_calibration.cpp and https://docs.px4.io/v1.18/en/advanced_config/esc_calibration (read).

On 2026-12-11 around 15:04 EST, with the owner reporting props removed and flight battery connected, QGroundControl's live MAVLink inspector reported about 11.8 V and current samples of 0.07 A and 0.48 A. These are idle, approximately 1 Hz readings, not measurements from the failed calibration. They do not establish a current sensor fault, nor explain the earlier abort. The user reported that no further external ESC markings are available beyond the saved photos.

After the owner disconnected the flight battery while leaving USB connected, QGroundControl's MAVLink battery message reported current unavailable (-1). Read-only `listener battery_status` on PX4 instead displayed `connected: False` and `current_a: 0.57867`; a later sample displayed `current_a: 2.77251` with `voltage_v: 0.67116`. The battery was disconnected throughout according to the owner. These internal readings are not current drawn from the disconnected flight battery. The values differ by more than the calibration guard's 1 A threshold, making false guard activation plausible, but these separate observations were not recorded during the failed attempt and do not prove its cause. USB-only analog sensor inputs may float; no battery-monitor parameter was altered, and this does not by itself establish the powered sensor's accuracy.

At approximately 15:07 EST, the owner was instructed to keep the flight battery disconnected for a diagnostic and QGroundControl's ESC calibration was started intentionally without connecting the battery. The same `ESC Calibration failed. Timeout waiting for battery` message appeared. With this firmware, the current-rise guard is the only path to that error in the routine, so the disconnected-state guard can reproduce the error without a battery connection. This test did not calibrate the unpowered ESCs; the cause of the earlier powered attempt remains unconfirmed. Do not equate a PX4 completion message with ESC endpoint acceptance.

The matching source `src/modules/battery_status/analog_battery.cpp` computes `current_a` from the analog input independently of the `connected` flag, and the calibration guard evaluates the current difference even when disconnected. This explains how disconnected-state values can reach the guard; it does not identify the electrical source of those values. When battery connection is detected in the first second, the calibration loop can exit before the current-rise guard becomes active; that timing offers a testable retry, not a guarantee. No sensor calibration or current-guard bypass was performed.

The owner explained that clicking Calibrate and connecting the battery within one second is impractical. The one-second suggestion was a hypothetical workaround for the observed guard, not a standard PX4 requirement; it was withdrawn. Official PX4 and QGroundControl directions start with the ESC battery disconnected and Pixhawk powered by USB, then connect the battery when prompted. Starting with the ESCs already powered is rejected when detected and can drive the motors at maximum if calibration is initiated. PX4's documented temporary `BATn_SOURCE` change applies to a specific setup in which a power module must remain powered while ESCs can be separately power-cycled; this aircraft's disconnected-input false reading does not establish that the workaround is appropriate. Sources: https://docs.px4.io/v1.18/en/advanced_config/esc_calibration and https://docs.qgroundcontrol.com/master/en/qgc-user-guide/setup_view/px4/esc.html.

PX4's calibration sends nominal 2000 then 1000 us; runtime 1100–1900 us is a different, configurable output range. Existing values are not evidence of ESC acceptance. Do not disable current detection to bypass the guard without understanding its cause.

## Research on possible approaches

- PX4 provides `BAT1_I_OVERWRITE` to replace the measured current with a fixed positive value while disarmed; the default zero disables the overwrite. The exact installed `src/lib/battery/battery.cpp` passes this constant as `battery_status.current_a` while unarmed, so it could suppress the current-rise guard's disconnected-state false trigger without disabling voltage reporting. Its effect on the current reading and its use in one calibration attempt are documented below; it is not a published general fix. It also masks genuine current rises while disarmed, including the calibration guard's safety signal; it must not be left changed inadvertently. A controlled props-off evaluation needs a parameter backup, reboot if required, deliberate restoration and verification, clear physical power-state coordination, and ESC compatibility. https://docs.px4.io/v1.18/en/advanced_config/parameter_reference#BAT1_I_OVERWRITE

  On 2026-12-11 around 17:56 EST, with the Pixhawk reporting flight battery disconnected and `actuator_armed.armed: False`, `BAT1_I_OVERWRITE` was temporarily set from 0 to 0.2 A. Read-only `listener battery_status` then showed `current_a: 0.20000` and `connected: False`. It was restored to 0 immediately and `param show BAT1_I_OVERWRITE` read back 0.0000. No motor command or calibration was sent. This confirms the override takes effect on this vehicle, not that ESC calibration will work. A full QGroundControl export before the test contains 1207 parameters, matching the first-flight ULog's 1207 parameter names: `data/first-flight-review/pixhawk-before-calibration-2026-12-11.params`. A separate disarmed SITL test changed and restored the same override: `data/first-flight-review/sim-idle-current-override.txt`. It does not reproduce the aircraft's analog sensor noise.

  At approximately 18:00 EST, after the owner confirmed readiness with propellers removed, the override was set to 0.2 A again and the owner initiated calibration and connected the battery. QGroundControl displayed `Calibration complete`; the owner reported hearing beeps. No description of the beep sequence or motor movement was obtained, so actual ESC endpoint acceptance and calibration support remain unconfirmed. The override was restored to 0 and independently read back as 0.0000 immediately afterward. With the battery connected PX4 reported 11.52 V and an implausible consumed estimate above 10,000 mAh for the 1,800 mAh pack, alongside an emergency-battery warning; the estimate is unreliable and actual cell condition under load is not established. Calibration completion does not establish readiness to fly. A refreshed parameter export `data/first-flight-review/pixhawk-refreshed-2026-12-11.params` has 1207 entries and `COM_FLIGHT_UUID 8`, matching the live Pixhawk reading, whereas the earlier export had cached counter value 6.
- PX4 documents temporarily changing `BATn_SOURCE` for a different arrangement where the power module must stay powered while the ESCs are power-cycled separately. It changes battery monitoring and is not evidence that the same method has solved this aircraft's disconnected analog current problem. https://docs.px4.io/v1.18/en/advanced_config/esc_calibration
- A forum user reported calibrating known T-Motor FLAME 200A ESCs directly with a receiver after QGroundControl failed. Their separate-power setup and verified ESC capability differ from this unidentified set; no direct receiver rewiring or throttle commands have been attempted on this aircraft. https://discuss.px4.io/t/px4-esc-calibration-timeout-waiting-for-bat/18941

## Evidence available without new flight

- Prior simulation (`sim/gazebo/params/qav250.params`, `docs/SIM_SETUP.md`, phase 10) used an estimated 250-size model. The generic roll rate P 0.15, D 0.003 produced 89 degrees/s RMS roll in the simulated hover; tested Holybro QAV250 gains steadied that model. These model dynamics, weight, inertia, thrust and motor lag are estimated. This supports PID tuning as a hypothesis only, not copying gains to the aircraft.
- A props-off calibration recording can distinguish the Pixhawk's message timeline, output commands and observed beep/motor behavior, if logging captures the sequence at sufficient rate. Actual motor response is needed; firmware identity and rated amperage cannot be established by slider tests. Request a purposeful test with an expected observation, not a repeat of motor-direction mapping.
- QGroundControl commands or an oscilloscope can show FC output pulse width/frequency; a separate tachometer or optical/audio measurement may compare motor RPM without propellers. Neither establishes loaded thrust, exact ESC rating or calibration storage. Motor current without props does not establish loaded current.
- A representative motor/prop on a proper thrust stand with known ESC and current instrumentation can measure loaded thrust and current; it is a separate hardware test, not a handheld or improvised props-on test.

## Related

[[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]] · [[projects/drone/findings/finding-126-first-flight-motor-commands-and-yaw|flight motor data]] · [[references/drone-gazebo-vehicle-models|estimated simulation]].

On 2026-12-11 the disarmed Pixhawk was rebooted with the flight battery connected to check whether the implausible accumulated discharge estimate reset. QGroundControl reconnected but initially reported an incomplete parameter list. The post-reboot battery status and persistence of the restored override were not verified before QGroundControl was minimized. A reboot may reset an accumulated counter; it does not establish the battery’s actual charge or health.

Follow-up after reconnecting USB: QGroundControl reported the Pixhawk connected, `param show BAT1_I_OVERWRITE` returned 0.0000, and `listener battery_status 1` reported `connected: False`, 0.67489 V, 2.58389 A and 17.82066 mAh discharged about 27 seconds after boot. This demonstrates a spurious disconnected current reading and accumulation while USB-powered; it does not measure flight-battery charge. Because the flight battery was not detected, the post-reboot connected-battery estimate could not yet be checked.

After the owner connected the flight battery with USB connected, a fresh `listener battery_status 1` reported `connected: True`, voltage 11.48903 V, current 0.07325 A, discharged 54.71849 mAh, remaining 0.50366, voltage-based estimate 0.50436 and warning 0. This counter is far below the earlier implausible 10,604 mAh, but had already accumulated 17.82 mAh with the battery disconnected and is not reliable as actual pack consumption. Pack voltage and voltage-based estimate are useful approximations, not per-cell measurements, a health test, or a loaded-current calibration. Exact reset time cannot be attributed solely to the prior reboot since the connection changed afterward.
