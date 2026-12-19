---
title: >-
  H3: No serial lead from the Pi to the Pixhawk
category: projects
tags: [drone, problem, bench]
node: problem
id: H3
area: bench
status: open
lane: bench or field
track: hardware
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-18T07:40:00Z
summary: >-
  The serial lead to TELEM2 is fitted and passes both ways (2026-12-18); the kill test over it is left
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# H3: No serial lead from the Pi to the Pixhawk

**Status:** open (open) · **Area:** bench · **Tested first in:** bench or field · **Who:** hardware (needs the owner's hands)

## Problem and evidence

The Pi reaches the Pixhawk through the PC; the serial lead to TELEM2 is not bought

## Fix

The lead from the build checklist (fitted 2026-12-17, passing both ways since 2026-12-18); the kill test again over it, with `node/config/bench.conf` (`docs/SIM_SETUP.md`, phase 9 step 4). To re-check the link: `tools/pi_bench/telem2_check.py` on the Pi (0 bad checksums and all three requests answered is a pass), and `tools/pi_bench/telem2_send.py 20` on the Pi while `tools/px4_shell.py COM3 "mavlink status"` on the PC reads what PX4 receives. Wiring sheets for both 3DR leads (serial from TELEM2, Pi power from PM02 #2), drawn 2026-12-17 on the owner's photos: `docs/qav250-reference/pi-leads-1-pin-map.png` and `docs/qav250-reference/pi-leads-2-where-on-your-drone.png`. The serial ground goes to Pi pin 14, since the fan uses pins 4 and 6.

## Test and pass mark

Phase 9's kill test on the lead: PX4 in Hold within 1.5 s

## History

- Entered 2026-12-09 from the roadmap's register (state then: open).
- 2026-12-17: the owner asked for help fitting the two 3DR leads; pin map, PM02 chain order and steps drawn as two sheets (see Fix).
- 2026-12-17, 19:03 to 19:20: leads fitted by the owner. The Pixhawk's messages reach the Pi cleanly enough to parse (about 23 KB/s); the Pi's reach the Pixhawk's TELEM2 corrupted (PX4 counts 1,120 B/s received against 136 B/s sent, one message parsed), and the Pi logs thousands of framing errors a second. Likely the common ground (B6 on pin 14); a continuity check comes next. Details in the build tracker's test log.
- 2026-12-18, about 02:31 to 02:35: the owner found lead B wire 6 off Pi pin 14 and refitted it. Rerun: both directions pass at 921600 (0 bad checksums from the Pixhawk; every Pi request answered; PX4 receives what the Pi sends, 136.7 B/s; Pi framing errors down to 2). The missing ground was the cause. Left: the kill test over the lead. The check on battery with lead A powering the Pi is its own page, [[projects/drone/problems/H13-the-pi-has-not-run-on-flight|H13]]; the owner put it off on 2026-12-18.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
