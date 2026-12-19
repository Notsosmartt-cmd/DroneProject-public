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
- 2026-12-15: two more stops. 16:17 (bugcheck 0x3B). About 21:42 (bugcheck 0x7F, a double fault, as on 12-04): two Blender renders, a Gazebo take-off and a comparison of models on the processor, which ran outside the lanes; 30 GB of memory free. Earlier that evening a PX4 program locked up in WSL's kernel (19:45), and Blender crashed seven times in one batch, inside its own code. Lost: one scene's index (rebuilt from its parts), two half-written pictures, one flight; all made again. The comparison now runs in a lane too. Memory still three mixed modules at 5200 MT/s.
- 2026-12-15 22:41: a value changed in memory between two reads, caught by accident. A Blender run of version 3.6's close-up batch (`winter_forest`, start 12) stopped on `KeyError: 'BézierCuuve'`. The code (`sim/shirt_render/raycast_bvh.py`, lines 67-70) stores an object's name in a table and looks the same name up on the next line; the lookup found a name with one letter changed. The other process read the same scene file without fault, and the run made again goes on. Unstable memory explains it; an overwrite inside Blender is possible too and was not ruled out. ^[inferred] Until the memory is tested, a wrong value that stops nothing would go unseen: pictures, labels and trained models included.
- 2026-12-15, between 22:44 and 22:55: the third stop of the day, bugcheck 0x1A (MEMORY_MANAGEMENT, 0x41790: a damaged page table). Running: two Blender renders and a Gazebo take-off. Nothing lost but one scratch file and the flight in the air. Memory still at 5200 MT/s. The owner: continue.
- 2026-12-16 00:18: not a stop of the PC, the session ended. The jobs it had started went on without their lane's lock, and the same jobs started again beside them: one training set (`cls_v3.6_pilot1_nobacks`) and four take-offs were written twice and thrown away. Fixed: `tools/heavy_guard.py` ends its job when it ends itself (tried by killing it), and a take-off first ends any other left over.
- 2026-12-16 01:02: another stop, the fourth since 16:17 on 12-15: bugcheck 0x4E (PFN_LIST_CORRUPT). Running: two Blender renders of version 3.6's unchanged code and nothing else. Crashes of Blender for each 100 stills: 0.3 (version 3.5 pilot, 12-10), 0.9, 2.0 and 2.8 (version 3.6's batches, evening of 12-15), about 17 (a sample of 41 stills, 00:40 on 12-16), with five different causes. A check from inside Windows (`tools/memcheck/memcheck.py`, 16 GB, 8 threads, 6 minutes) found no wrong word, which clears nothing: it is short and reaches a quarter of the memory. Memory still at 5200 MT/s. After a stop: `python -I tools/crash_damage.py` lists damaged files; the render chain repairs its own.

## Links

- Index: [[projects/drone/problems/problems|all problems]] · order of work: [[projects/drone/plan/work-order|the work order]]
- 2026-12-11 05:49: not a stop: Windows Update restarted the PC (event 1074, MoUsoCoreWorker), 4 minutes into Gazebo round R030, which was flown again. Owner's option: set Windows Update's active hours to cover the night runs, or pause updates while long jobs run (a system setting, not changed by an agent).
- 2026-12-11: the owner keeps the PC as it is for now (no BIOS change yet, no lower load): heavy jobs keep running in the two lanes, and a stop is recorded and the interrupted job run again.
- 2026-12-16, 05:43: stopped again, restarted 06:07: bugcheck 0x119 (the graphics scheduler), a Gazebo hand-over flight beside Blender stills. The one at 01:03 was 0x4E (memory page lists). `crash_damage.py`: 0 damaged of 10,503 files. The memory still runs at 5200 MT/s. Different codes each time point at the memory more than at one program; not proven.
- 2026-12-16, about 08:27: the C++ compiler crashed inside itself (gcc 13, `try_forward_edges`) on a test that had not been changed; the same build went through a minute later. Blender was rendering beside it.
- 2026-12-16, 08:39: stopped again, the third of the day: bugcheck 0xF7 (a stack cookie overwritten). Running: Blender stills and a Gazebo follow flight. `crash_damage.py`: 5 zeroed log files, all of the flight in the air (`cross_first5/place_nogps_200_250_2`, kept in `cross_first5_cut_off/`, flown again). The PC was shut down at 08:41 and started at 09:07. **The owner lowered the memory speed in the BIOS: 4000 MT/s and 1.10 V since then, 5200 before.** Three modules of two makes: 16 + 16 GB (KD5AGUA80-76B360G) and 32 GB (CMK32GX5M1B5200C40). To see whether this was the cause: count the stops, and Blender's crashes for each 100 stills, from 09:07 on (before: 0.9 to 2.8 on 12-15 and 12-16).
- 2026-12-16, about 10:22, with the memory at 4000 MT/s: the C++ compiler crashed inside itself again, in the same step of gcc as at 08:27 but on another file; the third try went through. The compiler's files are intact (`dpkg -V`). No stop of the PC since 09:07. So the lower memory speed alone has not cured it. The processor runs microcode 0x12F from BIOS 12.01 (2025-09-23), which already holds Intel's fixes for the voltage fault of this model; they do not mend a processor worn before they came. An answer that differs from one run to the next on the same input can come from the processor as well as from the memory.
- 2026-12-16, 11:54: a training run stood still for 16 minutes with no error, its data workers waiting, the graphics card idle, 15 GB of memory free; found by hand. Ended and started again. `tools/run_watched.py` now ends and restarts a training when nothing new is written for 6 minutes, and finished runs are kept. Whether this is the PC or the training library is not known.
- 2026-12-18, 09:51, with the memory at 4000 MT/s: a backup of the Pi's card failed its own check straight after it was written (`diff_2026-12-18_0950.tar.zst`, "Restored data doesn't match checksum"). Running: a Blender render, and a replay of flights on the processor. The same backup made again 23 seconds later is good (`diff_2026-12-18_0951.tar.zst`). Windows logged no disk error. A wrong value in memory or the processor explains it; the network and the disk were not ruled out. ^[inferred] The damaged file is kept and marked failed in `backup_log.csv`: do not restore from it.
- 2026-12-18, 11:57, with the memory at 4000 MT/s: the PC stopped again, bugcheck 0xF7 (a stack cookie overwritten), as on 2026-12-16 at 08:39. Two Blender renders of version 3.7's test batch were running in the render lane. Nothing of the batch was lost: all 3,496 pictures of the training batch pass their checksums. **Blender's crashes did not get fewer with the slower memory:** 48 crashed runs in 1,748 stills between 04:37 and 11:42, 2.7 for each 100 (0.9 to 2.8 at 5200 MT/s on 12-15 and 12-16). So the lower speed alone is not the cure.
- 2026-12-18, between 11:53 and 11:57, with the memory at 4000 MT/s: stopped again, bugcheck 0xF7 (a stack cookie overwritten, as on 12-16 at 08:39). Running: the version 3.7 stills in Blender and the Gazebo walking flights. `crash_damage.py`: 0 damaged of 3,692 files; no flight lost, the last one had just been saved. So the lower memory speed has not ended the stops.
- 2026-12-18, about 14:54, with the memory at 4000 MT/s: a training process of version 3.7 ended with 0xC0000005 (a memory access fault) just after its second run was finished and saved. A Gazebo flight was running beside it; 23 GB of memory free. Both saved models are whole. `tools/audit/scoreboard.py` now starts such a run again (codes from 0xC0000000 up only).
- 2026-12-18, 18:58, with the memory at 4000 MT/s: the C++ compiler crashed inside itself (`cfgcleanup.cc:580`) on a file nobody had changed, beside a training run; the second try went through. The same code had built on the Pi.
