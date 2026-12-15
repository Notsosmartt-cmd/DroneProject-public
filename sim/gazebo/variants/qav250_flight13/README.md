# QAV250 Flight 13 experimental model

This Gazebo Harmonic variant keeps the qav250 model ID and uses its own resource root. It leaves the original qav250 and the default launcher unchanged. Use the paired isolated launcher in data/flight-review-2026-12-13-2142/altitude. The simulator needs the stock PX4 mono_cam model and the WSL installation on this machine. All tests are software only.

## Assumptions

- Nominal complete airframe 730 g including the battery, Pixhawk, Pi and camera. Base link 660 g, four rotor links 5 g each, included camera 50 g. This lumps electronics and mounts together. Actual mass and center of gravity remain unknown.
- Physical rotation of each rotor link is +10° pitch in Gazebo FLU. PX4 FRD rotor axes follow the log selected by the runner. Both flights had mechanical tilt. Only Flight 13 had allocator compensation.
- Four equal effective thrust coefficients of 1.925036e-6 N/(rad/s)². This represents 1.48 times the original coefficient and is fitted to short Flight 13 motion, not a motor specification. Estimated inertia, contact box, ground friction, drag and actuator lag are retained. No prop strike, fabric, indoor GNSS error or pack voltage model is inferred.
- Reproduces the third flight's first climb approximately. Fails independent log 11 validation. For sensitivity, compare the 1.20 and 1.30 variants in the evidence folder. Never use these coefficients to select a real-world hover command.

## Reuse

In WSL from /mnt/g/DroneProject/data/flight-review-2026-12-13-2142/altitude run one fresh case, for example

    unshare -Urnpf --mount-proc bash run.sh thirdRepeatA

The wrapper requires its own PID and network namespace. It starts only the simulated controller and model. The script uses the project launcher and prior isolated setup. No serial port or forwarding. See the evidence README and wiki finding 185 for validation and naming. Do not run drive.py outside the wrapper.
