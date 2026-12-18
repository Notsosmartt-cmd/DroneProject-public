---
title: >-
  Finding 238: The whole chain runs over the Pi's lead to the Pixhawk, and the 192 px shirt model fits one person a picture, not two
category: projects
tags: [drone, finding, audit]
node: finding
id: 238
number: 238
status: recorded
sources:
  - "conversation"
created: 2026-12-18T08:22:48Z
updated: 2026-12-18T08:22:48Z
summary: >-
  The whole chain runs over the Pi's lead to the Pixhawk, and the 192 px shirt model fits one person a picture, not two
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-18
---

# Finding 238: The whole chain runs over the Pi's lead to the Pixhawk, and the 192 px shirt model fits one person a picture, not two

*2026-12-18, about 02:32 to 02:56 by the Pi's clock. The Pi 4 on its wall adapter, its serial lead on the Pixhawk's TELEM2, the Pixhawk on the PC's USB, no battery, disarmed. The node as built on the Pi that night (1,044 checks).*

## What was found

**The lead.** Three runs of `telem2_check.py`: about 22.9 KB/s, 0 bad checksums, 9 of 9 requests answered. All 1,207 of the Pixhawk's settings read over it in 6.4 s.

**The program as the service would start it** (`bench.conf` and the package's `pi-follow.txt`), 5 minutes in standby, the camera, the detector on its chip and the Pixhawk over the lead together:

| | Measured |
|---|---|
| Pictures looked at | 14.0 a second to the end (4,160), the longest wait between two 81 ms |
| Connected to the Pixhawk / "ready" announced | 4.7 s / 5.3 s after the start |
| Framing errors on the lead | none new |
| Pi | 42 to 47 C, never throttled, about 1.2 of its 4 cores |
| Closing | clean |

**The shirt model at 192 px against 128 px,** two runs each, turn about:

| | 128 px | 192 px |
|---|---|---|
| Alone, a crop (400 crops, median) | 14.3 and 14.7 ms | 24.1 and 24.4 ms |
| In the node's own pipeline, one person in the picture (105 pictures, median) | 26.9 and 26.7 ms | 40.0 and 40.1 ms |

Pictures come every 71 ms. At 192 px one person fits and two would take about 80 ms (twice the one-person time, not measured), so pictures would be skipped just when somebody else is near. It is no better on the real clips ([[projects/drone/findings/finding-235-on-the-drones-whole-chain-no|finding 235]]). **The node stays at 128 px.**

## What this does not show

- Nobody was in view of the camera: the room was dark (about 2 lux by the camera's own reading), so neither the shirt check behind the chip nor the camera's focus could be judged.
- Nothing was armed, so the kill test over the lead is still owed ([[projects/drone/problems/H3-no-serial-lead-from-the-pi-to|H3]]). The Pi was not on the drone's battery ([[projects/drone/problems/H13-the-pi-has-not-run-on-flight|H13]]).
- The 192 px model timed is version 3.6's base, not the version 3.2 one scored in finding 235; the two have the same layers and size.

## Record

`tools/pi_bench/owed_chain.sh` (run it on the Pi), `tools/px4_params.py`; outputs in `tools/audit/results/2026-12-18/owed_chain/`. The Pixhawk's settings as read: `data/bench-2026-12-18/pixhawk-before-package.params`.

## Leads to

[[projects/drone/problems/H11-tests-still-owed-on-the-physical-pi|H11]] rows 6 and 9, [[projects/drone/problems/D5-the-node-cuts-crops-differently-from-training|D5]], [[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]]
