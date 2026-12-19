---
title: >-
  H13: The Pi has not run on flight power through lead A
category: projects
tags: [drone, problem, bench]
node: problem
id: H13
area: bench
status: done
lane: bench, props off
track: hardware
blocked_by: "the owner's yes"
sources:
  - "conversation"
created: 2026-12-18T07:57:59Z
updated: 2026-12-19T20:00:25Z
summary: >-
  Lead A (PM02 #2 to Pi pins 2 and 9) was first on the drone's battery on 2026-12-19 without a low-voltage flag; PM02 #2 was not metered
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-18
---

# H13: The Pi has not run on flight power through lead A

**Status:** done on 2026-12-19, except PM02 #2's voltage, which was not metered (the owner's decision) · **Area:** bench · **Who:** hardware (the owner's hands; an agent reads the Pi and the Pixhawk)

## Problem and evidence

On the drone the Pi is to run from the second power module only, through lead A (a 3DR MRC0202 from PM02 #2's 6-pin socket to the Pi header). The owner fitted it on 2026-12-17 by the sheets `docs/qav250-reference/pi-leads-1-pin-map.png` and `pi-leads-2-where-on-your-drone.png`, and the power chain is now battery, PM02 #1 (Pixhawk POWER), PM02 #2 (lead A), the quad (`docs/BUILD_CHECKLIST.md` section 4, step 3, changed 2026-12-17). Neither has carried battery power yet:

- PM02 #2's output has never been metered (build tracker, parts table).
- Every Pi test so far ran on the Apple 20 W USB-C adapter. Lead A was left unplugged for the serial checks of 2026-12-17 and 2026-12-18 ([[projects/drone/problems/H3-no-serial-lead-from-the-pi-to|H3]]).
- PM02 V3 gives 5.2 V, 3 A at most on its small socket (Holybro's power-module comparison, read 2026-12-17). The Pi 4 browned out on a weak supply on 2026-12-04, so a loaded run is part of the check.

## Fix

The check below, props off, with the owner at the drone and an agent on the PC reading the Pi (Ethernet, 192.168.50.2) and the Pixhawk (USB, COM3). Stop at the first step that fails, take the battery out, and record what was seen.

**Rules for the whole check**
- Props off. The radio in the owner's hand, disarmed.
- Never plug the Pi's USB-C adapter in while lead A is on the Pi: the two supplies would push into each other through the PM02.
- TELEM2 pin 1 (5 V) never goes to the Pi; it stays taped, as do PM02 wires 2, 3, 4 and 6.
- Shut the Pi down before the battery comes out.

**Before (owner, everything unpowered)**
1. Battery charged; read its voltage with the meter or the cell checker and write it down.
2. Pi's USB-C adapter unplugged from the Pi. Lead A pulled off the Pi's pins 2 and 9 (leave it in PM02 #2). Lead B (serial) stays on pins 8, 10 and 14.
3. Ethernet from the Pi to the PC and the Pixhawk's USB to the PC may stay in.

**Step 1: the chain alone, through the smoke stopper (owner)**
4. Battery in through the TBS Smoke Stopper. The bulb should flash and go dark; if it stays lit, battery out and stop. PM02 #2 sits in the main current path since 2026-12-17, so this is the first power through the new order.
5. Meter PM02 #2's output at lead A's free sockets: red wire 1 to wire 5 (ground). Expect about 5.2 V; stop if it is under 5.0 V or over 5.4 V (a band chosen around the spec value, an estimate). Wire 2 should read the same as wire 1; wires 3 and 4 are the sense lines, a fraction of a volt to a few volts.
6. Agent: QGroundControl or `tools/px4_shell.py` reads the battery voltage the Pixhawk sees; compare it with the meter. Battery out.

**Step 2: the Pi on lead A (owner, then agent)**
7. Battery out, smoke stopper off. Fit lead A: wire 1 (red) to Pi pin 2, wire 5 to pin 9 (sheet 1). Check that pin 2 is not the fan's pin 4, then that the USB-C adapter is unplugged.
8. Battery in, straight to the XT60 (the smoke stopper can sag under the Pi's start-up draw). The Pi's red LED should stay on and the green flicker while it boots.
9. Agent: wait for the Pi to answer (`ping 192.168.50.2`, then `ssh -i ~/.ssh/drone_pi drone@192.168.50.2`). Read `vcgencmd get_throttled` (pass: `throttled=0x0`) and `tail /var/log/pi-power.log` (the `pi-power-watch` service writes a line whenever the flags change).
10. Agent: two minutes of load, as in flight: `stress-ng --cpu 4 --timeout 120s &` and the camera with its on-sensor detector, `rpicam-hello -n -t 120000 --post-process-file /usr/share/rpi-camera-assets/imx500_mobilenet_ssd.json`. Read `get_throttled` every 10 s during the run and once after it. Note the current QGroundControl shows before and during the load: PM02 #1 now measures the Pixhawk and the Pi together, so the difference is the Pi's draw (useful for [[projects/drone/problems/H2-esc-rating-weights-and-hover-time-are|H2]]).
11. Agent: the serial link with both grounds in place: copy `tools/pi_bench/telem2_check.py` to the Pi and run `sudo python3 /tmp/telem2_check.py`, then `sudo cat /proc/tty/driver/ttyAMA`.
12. Agent: `sudo shutdown -h now` on the Pi; owner waits until the green LED stops (about 10 s), then battery out.

## Test and pass mark

All of these, recorded in the build tracker's test log with the times:
- The smoke stopper goes dark in step 4; PM02 #2 reads 5.0 to 5.4 V in step 5.
- The Pi boots on lead A alone and answers on 192.168.50.2.
- `throttled=0x0` at idle, through two minutes of `stress-ng` with the camera running, and after; no new flagged line in `/var/log/pi-power.log`.
- `telem2_check.py`: 0 bad checksums from the Pixhawk and every request answered (PARAM_VALUE, COMMAND_ACK, AUTOPILOT_VERSION), with the Pi's framing-error count staying in single figures, as on 2026-12-18 on the wall adapter.
- Nothing warm to the touch at the PM02s or the lead after the run.

If `get_throttled` shows under-voltage (bit 0 now, bit 16 since boot), suspect lead A's contacts on pins 2 and 9 first, then the PM02's 3 A limit; record it and do not fly the Pi on this supply.

After a pass: [[projects/drone/problems/H3-no-serial-lead-from-the-pi-to|H3]]'s kill test can run with the Pi on lead A (`docs/SIM_SETUP.md`, phase 9 step 4, with `node/config/bench.conf`, which already connects on `serial:///dev/serial0:921600`).

## History

- 2026-12-18: written after the serial link passed on the wall adapter ([[projects/drone/problems/H3-no-serial-lead-from-the-pi-to|H3]]); the owner chose not to run it on battery yet.
- 2026-12-19, 14:28 to 14:51: **run, propellers off, kill on from 14:33.** Both leads are fixed at the Pi's pins, so lead A could not be metered free of the Pi, and the owner chose to go on without a meter: **PM02 #2's output is not measured**. PM02 #1, the same kind, gives 5.13 to 5.15 V (six flight logs).
  - Through the smoke stopper: the Pi started on lead A, `throttled=0x0`, battery 11.95 V.
  - Straight on the battery (12.34 V): two minutes of `stress-ng` on four cores with the camera and its detector: `0x0` every second and after, 56 degrees at most, 1,500 MHz throughout, battery 12.24 V under load. No new line in the Pi's power log.
  - Serial link with both grounds: 1,517 messages in 5 s, 0 bad, every request answered, 1 overrun.
  - Nothing hot at the power modules (owner). `shirt-node` starts by itself and is ready about 13 s after the Pi's kernel starts.
  - The Pixhawk's current reading is 0.00 A at this small draw. Estimate for the electronics: 0.7 to 0.9 A, from the parts and the drop from 12.34 to 12.02 V in 16 minutes.

## Links

- The wiring: `docs/BUILD_CHECKLIST.md` section 4, steps 3 and 8; the sheets in `docs/qav250-reference/`.
- The physical state: [[projects/drone/drone-build-tracker]]. The list it sits on: [[projects/drone/plan/work-order-hardware|the hardware work order]].
- Index: [[projects/drone/problems/problems|all problems]]
