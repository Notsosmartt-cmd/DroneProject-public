---
title: >-
  S9: Programs crash on this PC under load
category: projects
tags: [drone, problem, simulator]
node: problem
id: S9
area: simulator
status: open
lane: bench or field
track: hardware
sources:
  - "local: docs/STAGED_PLAN.md (register, moved 2026-12-09)"
created: 2026-12-10T04:04:54Z
updated: 2026-12-10T13:26:07Z
summary: >-
  Programs crash on this PC under load: WSL's Python while building the Pine Ridge world (twice) and while scoring one set; whole-PC stops on 2026-12-04 and 2026-12-05 (three mixed memory modules run above their standard speed)
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# S9: Programs crash on this PC under load

**Status:** open (open) · **Area:** simulator · **Tested first in:** bench or field · **Who:** hardware (needs the owner's hands)

## Problem and evidence

Programs and the whole PC stop under load: WSL's Python while building the Pine Ridge world (twice) and while scoring one set; whole-PC stops with seven different stop codes from 2026-11-26 to 2026-12-10, a stop at 03:18 on 2026-12-10 while a Gazebo round, two Blender processes and training ran together ([[projects/drone/findings/finding-091-the-pcs-crashes-come-under-combined|finding 91]]). Three mixed memory modules (2 x 16 GB Kingston on one channel, 1 x 32 GB Corsair on the other) run at 5200 MT/s, above their standard 4800. Another stop at 13:36 on 2026-12-10, a hypervisor error (0x20001, an unhandled page fault inside the hypervisor), while a Gazebo round and two Blender renders ran with 30 GB of memory free ([[projects/drone/findings/finding-107-a-second-stop-under-gazebo-and|finding 107]]); the memory settings were unchanged.

## Fix

**The owner (hardware work order):** in the BIOS, the memory at its standard speed (XMP or EXPO off, 4800 MT/s, or 4400 with two modules on one channel); better, two matched modules only. Intel's Extreme Tuning Utility (XTU) is installed and its service runs at start-up: open it and make sure no tuning profile (undervolt, core ratios, power limits) is applied, or reset it to defaults. Then a memory test (Windows Memory Diagnostic, or MemTest86 from a USB stick) and, if anything still stops, Intel's default power settings for the 13900K. To name the faulting module, the minidumps read as administrator (`C:\Windows\Minidumps`).

**Agents (2026-12-10):** heavy jobs go through `tools/heavy_guard.py` in two lanes, one Gazebo round beside one NVIDIA-card job, with 12 GB free before each starts (the owner's decision at 08:30; from 03:30 to 08:30 they ran one at a time). From 17:32 to 19:00 a Blender job also held the Gazebo lane; the owner then decided that renders and Gazebo rounds keep running side by side ([[projects/drone/findings/finding-107-a-second-stop-under-gazebo-and|finding 107]]).

## Test and pass mark

A memory test pass, then a week of renders and sets without a stop.

## History

- Entered 2026-12-09 from the roadmap's register (state then: open).
- 2026-12-10: another stop at 03:18 under combined load (finding 91); the heavy-job guard written; the owner's steps spelled out under Fix.
- 2026-12-10 08:30: the owner removed the one-at-a-time rule; two lanes with a memory check instead.
- 2026-12-10 13:36: a hypervisor error under a Gazebo round and two Blender renders (finding 107); Blender jobs held both lanes until 19:00, when the owner kept them side by side; XTU added to the owner's steps.
- 2026-12-10 18:56-18:58, the owner's XTU screenshots: no tuning applied. Core voltage and its offset default (0.000 V, adaptive), no per-core voltage offsets, ratios stock (58x on two cores, 55x all-core, E-cores 43x/41x), cache at default, power limits Intel's original 125 W / 253 W / 56 s, Processor Core IccMax 400 A (Intel's later default guidance for the 13900K is 307 A). The monitor read 86-87 °C package temperature at 15-70% processor use while a render ran, with "Thermal Throttling: Yes" and "Power Limit / Current Limit Throttling: Yes" at times: the processor runs hot. Memory: XTU lists the Corsair module's XMP profile (5200, 1.25 V); Windows reports all three modules configured at 5200 and 1.40 V. Undervolt ruled out; left: the memory speed and voltage, the cooling, IccMax.
- 2026-12-11 01:19 (event 6008; the bugcheck record at 01:30 after the restart): another stop, bugcheck 0x3D (an interrupt exception not handled), the ninth different code. Running: only the video test set 2 render, two Blender processes on the RTX card; no Gazebo, the AMD card idle, 15-25 GB free. So the stops do not need Gazebo beside Blender; heavy load on the processor and memory is the common factor, which points again at the memory settings (the owner's steps above).
- 2026-12-11 20:22: WSL's Linux kernel panicked during a Gazebo flight (round gfn14, nothing in the render lane); Windows stayed up, the flight and three after it were lost. The report (`%LOCALAPPDATA%/Temp/wsl-crashes/kernel-panic-1797038542-*.txt`): a fatal exception in an interrupt, a garbage pointer in `complete()` reached from the Hyper-V message path, with the graphics driver `dxg` failing around it. The only other report (2026-12-05) is a corrupted kernel stack while the node ran. Both are memory corruption, which fits unstable memory but also a fault in WSL's graphics driver; neither is shown.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- 2026-12-11 05:49: not a stop: Windows Update restarted the PC (event 1074, MoUsoCoreWorker), 4 minutes into Gazebo round R030, which was flown again. Owner's option: set Windows Update's active hours to cover the night runs, or pause updates while long jobs run (a system setting, not changed by an agent).
- 2026-12-11: the owner keeps the PC as it is for now (no BIOS change yet, no lower load): heavy jobs keep running in the two lanes, and a stop is recorded and the interrupted job run again.
