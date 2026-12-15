# First manual flight review — December 11, 2026

## Evidence

- Source video: `G:\DroneProject\FirstManualFlight.MOV` (47.46 seconds). Stills are saved in this folder at 7, 15, 20, 25 and 38 seconds, and `contact.jpg` provides an overview. Video and log timestamps were not independently synchronized.
- QGroundControl showed eight onboard logs, IDs 0–7. Today's IDs 6 and 7 were downloaded without deleting onboard copies. QGC lists them at 12:45 and 12:46; their durations are approximately 10.5 and 42.6 seconds. Copies of both ULogs are in this folder.
- The longer log records Stabilized mode at the start, then Altitude mode at 21.3 s. The commander reports kill engaged at 36.6 s and disarm at 41.6 s. The physical output signals go to the disarmed value shortly after kill is engaged; controller commands displayed after this are not motor operation.

## Findings

The video shows the drone moving and rotating over the carpet without a sustained climb. Its small size and the floor make it difficult to independently measure a brief liftoff. PX4 reported takeoff in both logs, but that flag alone does not establish actual altitude; the longer log reported no valid horizontal position or downward distance measurement.

The longer log records throttle-stick input up to approximately 89% of travel. Motor 2's normalized controller command reaches its maximum for roughly one-third of samples in the initial Stabilized section, and for all sampled moments during the Altitude section before kill. At 24 seconds the four motor commands are approximately 20%, 100%, 36%, and 26%; these are commands, not measured RPM or thrust. The output assignment in this log maps Motor 2 to AUX output 3. The log does not establish its physical corner, a failed motor, or the root cause. Ground contact and the flight controller's takeoff/attitude estimates can influence its commands. Check motor ordering, directions, prop pairing, mounting, and sensor orientation before drawing a hardware conclusion.

The longer log reports voltage between about 10.83 V and 13.12 V, peak current about 11.64 A and a change in estimated consumed charge of about 59 mAh over the log. The readings depend on the power sensor and its calibration. There are repeated over-voltage messages; check pack voltage and individual cells with a charger or battery checker and compare measured pack voltage with QGC. The log alone does not prove an overcharged pack. The log did not report an active vehicle failsafe during this attempt.

GPS measurements were recorded but were poor for a flight path indoors; the longer log's horizontal position-valid flag remained false. Battery current and estimated consumption were logged; their accuracy has not been independently verified. The Pi was not needed to save these logs.

## Suggested next checks

1. Remove all propellers and disconnect the flight battery while handling the aircraft. Inspect propellers and mounting for damage or slipping.
2. Reconnect as required by QGroundControl and, with all props removed, use Actuators to identify which physical corner is Motor 2 / AUX 3. Test each motor at low speed, one at a time, and compare location and spin direction with the configured diagram. Verify that the right handed propeller goes on each motor and produces downward airflow when correctly fitted; refit only after checks are complete. Compare all four motors for roughness or obvious differences.
3. Check QGroundControl's attitude display moves in the correct directions as the unpowered-prop aircraft is tilted by hand. Confirm the configured board orientation matches the actual mounting; do not change it by assumption.
4. Compare the battery's independently measured pack and cell voltages to QGroundControl. Investigate the warning and calibrate the power sensor if its reading is wrong.
5. Share the Actuators diagram, which physical motor turns for Motor 2, and the battery readings for the next diagnosis. Avoid another powered flight until the motor and voltage checks are understood.

## Storage

The onboard logs are ULog files on the Pixhawk microSD under `/fs/microsd/log/2026-12-11/`; today's filenames recorded in the logs are `17_45_21.ulg` and `17_45_36.ulg` (UTC). The downloaded filenames in QGroundControl are labeled by their displayed local dates and times. The Pixhawk was configured to log while armed (`SDLOG_MODE=0`), with a 1024 MiB maximum file size and log rotation enabled. Total card capacity and free space were not determined. Eight logs is the current count, not a fixed maximum. Download copies to preserve them as the card fills.

## Update after pilot's clarification

The pilot reports that the drone did briefly lift a few inches and that it tipped over multiple times, with some propellers contacting the ground and temporarily stopping. The camera angle did not allow independent height measurement. Ground contact and the associated control response are a plausible explanation for at least some motor-command imbalance; the logs alone do not establish whether the maximum Motor 2 command occurred while its propeller was obstructed or identify a faulty motor. The pilot also recalls possible differences in motor free-spin; inspect all propellers for impact damage and compare motor rotation by hand with the battery disconnected and propellers removed. A free-spin time comparison alone is not diagnostic.

## Construction records and actuator mapping reviewed

The December 7 build tracker records a propellers-off motor identification and a subsequent repeat direction test using tape markers. Aircraft-facing-forward positions: Motor 1 front right, CCW, AUX 2; Motor 2 rear left, CCW, AUX 3; Motor 3 front left, CW, AUX 4; Motor 4 rear right, CW, AUX 1. Directions were reported by the owner, viewed from above. The December 11 flight ULog records the same AUX function assignments and configured motor geometry. It does not measure motor direction or verify current physical wiring/propeller handedness. This identifies the previously highlighted Motor 2 as the previously tested rear-left motor, provided wiring remained unchanged. Ground contact and attempted corrections limit interpretation of its high command.

The December 6 fit photographs show battery and Pi placed at opposite ends, but do not establish the balance or their exact placement for this flight. No center-of-gravity measurement was found. The earlier attitude direction test was recorded as passing for the stated front, and the log retains SENS_BOARD_ROT=4 (Yaw 180). The owner did not obtain a useful measurement from a manual balancing attempt. No configuration was changed or motor run during this records review.

## Later video and audio synchronization review

A later candidate alignment and frame review is documented in `video-review/review.md`; it supersedes the earlier statement that the video and logs had not been aligned. The candidate offset remains approximate and cannot prove individual propeller contact or stopping.
