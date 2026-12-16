---
title: >-
  S7: The QAV250 model is built from estimates
category: projects
tags: [drone, problem, simulator]
node: problem
id: S7
area: simulator
status: done
lane: bench or field, then Gazebo
track: software
blocked_by: ""
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-16T00:13:46Z
summary: >-
  The QAV250 model is built from estimates (0.73 kg, hover 0.598); the chain flies the x500 (2 kg, 500 mm)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# S7: The QAV250 model is built from estimates

**Status:** open · **Area:** simulator · **Tested first in:** Gazebo, against the saved flight logs · **Who:** software (an agent can close it)

## Problem and evidence

The QAV250 model is built from estimates (0.73 kg, hover 0.598); the chain flies the x500 (2 kg, 500 mm).

Since 2026-12-15 there is something to fit it to. Flights 13 to 34 give the push of the motors per kilogram against the motor command and the battery's voltage, the forward tilt of the thrust and the battery's resistance ([[projects/drone/findings/finding-190-hover-throttle-follows-the-battery-voltage|finding 190]]). The model fitted to flight 13 ([[projects/drone/findings/finding-185-cross-flight-gazebo-model-and-altitude|finding 185]]) hovers at one command at any voltage and matches that flight only. Both models answer a torque command more sharply than the logs suggest ([[projects/drone/findings/finding-194-the-simulated-qav250-turns-more-sharply|finding 194]]).

## Fix

Refit the model to the law of finding 190: thrust that follows the command times the voltage, a battery that sags with the current (about 65 milliohm), the rotors tilted 10.5 degrees forward. The mass stays the estimate of 0.73 kg; the law is per kilogram, so the hover and the climb do not depend on it. The model gets a record of its own: which flights it was fitted to and which were held back. Then make it the chain's drone.

The first plan (weigh the drone, log a hover) is the owner's to drop or keep; the owner said on 2026-12-15 that the logs and videos are the measurement.

## Test and pass mark

1. Simulated hover command within 5% of the logged law at 12.0, 11.0 and 10.2 V (0.52, 0.56, 0.61).
2. Fitted without flights 30 and 34, the model replays their motor commands and gives their push to within 1 m/s2 rms.
3. The torque response cannot be fixed from the logs: the take-off tests are flown at 0.3, 0.6 and 1.0 of the present model's.

## Plan

**Needs:** nothing. **Unblocks:** S27, S28.

**Change:** `tools/flight_model/fit.py` (new), `tools/flight_model/voltage.py` (new), `sim/gazebo/variants/qav250_logs/` (new: the model, its PX4 settings, `RECORD.json`), `sim/gazebo/run_sim.sh` (an option `--variant FOLDER`: its models folder first on the path, its settings loaded last).
**Leave alone:** `sim/gazebo/models/qav250/`, `sim/gazebo/variants/qav250_flight13/`, the flight logs, the PX4 tree.

**Steps**

1. **Fit.** Move sections 2 and 3 of `data/flight-review-2026-12-15/crossflight.py` into `fit.py`, with `--hold-out 30,34`. *Check:* with nothing held out it gives k 0.2549, tilt 10.5 degrees and 0.89 m/s2, as finding 190.
2. **Turn the fit into model numbers.** Push per rotor = mass x k x (u x V)^2 / 4. Keep the model's `motorConstant` 1.3007e-06; full speed is then 189 rad/s for each volt: 2,269 at 12.0 V, 2,080 at 11.0 V, 1,929 at 10.2 V.
   - `SIM_GZ_EC_MAX1` to `4` = 189 x volts; `SIM_GZ_EC_MIN1` to `4` = 0, since the law goes through zero.
   - `maxRotVelocity` 2,500 in the model, so it never clips. The low-battery case of 2026-12-14 lowered this number alone, which a hover never reaches.
   - Rotors pitched 0.1833 rad (10.5 degrees). PX4's own rotor axes stay at the real drone's 10 degrees.
3. **Hover at three fixed voltages**, one launch each: 12.0, 11.0, 10.2 V. *Check:* test 1.
4. **Let the battery sag.** `voltage.py` runs in WSL beside PX4: it reads `/qav250_0/command/motor_speed` from Gazebo, works out the current (its law fitted in step 1), the volts (no-load volts minus 65 milliohm x amps) and sets `SIM_GZ_EC_MAX1` to `4` twice a second with `px4-param set`. PX4's Gazebo bridge takes a changed setting in flight (`GZBridge.cpp`, `updateParams`), and the log keeps every value. *Check:* about 0.8 V of drop from idle to hover; no step moves the height by more than 5 cm (smaller steps if it does).
5. **The held-out flights.** Give the fitted law the commands and volts of flights 30 and 34. *Check:* test 2. Compare the push, not the path: motor commands replayed without a pilot tip the drone over.
6. **Three turning responses.** Copies of the model with the inertia times 1, 1.67 and 3.33, for a response of 1.0, 0.6 and 0.3. *Check:* each hovers for 30 s on the Pixhawk's own rate gains. Those gains shook the first model at 88 degrees a second (finding 134), so look at the turning rate first.
7. **Write it down.** `RECORD.json`: flights fitted, flights held out, every number and the log files' SHA-256. A finding with the three tests.

**Run:** `tools/flight_evidence/.venv/Scripts/python.exe tools/flight_model/fit.py --hold-out 30,34`; flights through `python -I tools/heavy_guard.py run --lane gazebo NAME -- ...`, with `--headless --no-qgc`.

**If it fails:** hover command off by more than 5%: check `SIM_GZ_EC_MIN` is 0 and nothing clips. Off at 10.2 V only: use the other law of finding 190 (volts to the power 2.98; 0.46 m/s2 on the flight left out). Shaking at one response: record it, go on with the others; it is a result for S28.

## History

- Entered 2026-12-09 from the roadmap's register (state then: waits on the drone).

- 2026-12-15: no longer waits for H2. The owner: no more hardware tests or flights before the automatic take-off; the flight logs and videos are enough to copy the drone. Evidence and a new test written in from findings 190 and 194.
- 2026-12-15, later: the owner: no hover by hand; the automatic take-off is tested on this model ([[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]]).
- 2026-12-15: build plan written at the owner's request, from the code as it stood that day. Nothing built yet.
- 2026-12-15, evening: built and tested ([[projects/drone/findings/finding-206-the-simulated-drone-fitted-to-eight|finding 206]]). Test 2 met (0.67 and 0.32 m/s2). Test 1 met at 11.0 and 10.2 V; at 12.0 V the hover command is 0.487, 6% under the 0.52 written here, because the fit moved to a law that follows the volts to the power 3 and no log covers that voltage. Test 3: shakes at a response of 1.0, steady at 0.6 and 0.3. The take-off tests fly 0.6 and 0.3.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
