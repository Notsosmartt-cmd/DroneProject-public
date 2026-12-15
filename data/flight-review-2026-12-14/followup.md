# Altitude and hover follow-up, 14 Dec 2026

Real log 34, video seconds 111–121. Stick maximum 47.8% and median 39.4%. Mean requested speed −0.086 m/s up, estimated −0.138, height derivative −0.051. Mean reconstructed feedback −0.126. Barometer fell 0.30 m and local height fell 0.40 m while the aircraft rose in frame past fixed features. No calibrated camera depth. At 120–132 s local and pressure heights rose while estimated velocity still averaged downward. The latter interval includes time out of frame. These intervals overlap. Stick intent unknown. Hover estimator valid flag false in the first window. No basis to set hover thrust from this sample.

Method in height34.py and height34.txt. Firmware hash 935addf1d6 matches the real log. MulticopterPositionControl.cpp lines 549–556 blend the derivative of height into velocity feedback when commanding vertical speed with no altitude target. Weight capped at one using absolute speed request divided by MPC_LAND_SPEED (0.7). Approximate replay from sampled signals, assumes valid inputs and ignores internal filtering. Flight data alone cannot isolate the error. Compare independent ground range with baro and both IMUs before tuning.

Median M1–4 requests, 2.5 to 0.5 seconds before first kill in 23, 27, 30, 32, and log relative 12–24 s in 34. All windows reported torque achievable. Commands provide no loaded RPM measurement.
 
    23   .525 .610 .551 .608
    27   .472 .548 .495 .549
    30   .507 .550 .526 .555
    32   .560 .637 .600 .636
    34   .582 .635 .626 .633

Simulation only. Private WSL loopback namespaces, Gazebo Harmonic with qav250_flight13, 730 g nominal, 10 degrees, barometer reference, simulated navigation, 18 s per trial. Kept flight 13 controller profile except explicit target and reference. Original hover directory is invalid due to empty target during initial trials. Exclude it. test1.5 and test2.5 contain verified independent runs, parameter snapshots in ULogs, wrapper, CSV and result.txt. End of run is simulator shutdown, no landing evaluation. Estimated mass derives from component budget, no measured thrust. No physical writes.

## Follow-up · 2026-12-14 16:20 EST

Two isolated automatic Gazebo takeoffs with the [[projects/drone/findings/finding-185-cross-flight-gazebo-model-and-altitude|experimental model]]. Verified 1.5 and 2.5 m targets in simulated logs. Ground truth last two seconds averaged 1.606 and 2.440 m respectively. Peak horizontal excursions 1.390 and 1.396 m before settling near 10 degrees nose-up. Final mean motor command ~0.476 compared with ~0.62 during a real moving segment. Different conditions preclude a mass inference. No real indoor position source, altitude anomaly or kill transient reproduced. Defer physical automation. No live changes.

Log 34 at 111–121 s shows mean requested downward velocity 0.086 m/s, estimated downward 0.138 and approximate blended feedback downward 0.126. Visible rise against wall features while local height fell about 0.40 m. Control intent unknown. A persistent motor fault is low priority on current evidence. See [full methods and motor comparison](file:///G:/DroneProject/data/flight-review-2026-12-14/followup.md) and [height chart](file:///G:/DroneProject/data/flight-review-2026-12-14/Sixth/height34.png).
