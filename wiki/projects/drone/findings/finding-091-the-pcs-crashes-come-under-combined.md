---
title: >-
  Finding 91: The PC's crashes come under combined heavy load, with seven different stop codes: the mixed memory run above its standard speed is the likely cause
category: projects
tags: [drone, finding, audit]
node: finding
id: 91
number: 91
status: recorded
when: 2026-12-10 03:20-03:30
sources:
  - "local: tools/heavy_guard.py"
created: 2026-12-10T08:24:28Z
updated: 2026-12-10T08:24:28Z
summary: >-
  The PC stopped at 03:18 with a bugcheck while a Gazebo round, two Blender processes and training ran together. Seven different stop codes since 11-26, all under load; three mixed DDR5 modules run at 5200 instead of their standard 4800, two on one channel. Heavy jobs now take turns (tools/heavy_guard
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 91: The PC's crashes come under combined heavy load, with seven different stop codes: the mixed memory run above its standard speed is the likely cause

*Read from Windows' own records after the stop of 2026-12-10 03:18, at 03:20-03:30.*

## What was found

**The stop of 2026-12-10 03:18:** bugcheck 0x3B (a system service exception, status 0xC0000602, a fail-fast) with a minidump saved. Running at that moment, all started by one session: a Gazebo round (PX4, Gazebo on the AMD card, the node), the version 3.5 smoke test in Blender, a second Blender process planning a video clip, and classifier training on the NVIDIA card.

**Every recorded stop since 2026-11-26** (System log, Kernel-Power 41 and bugcheck 1001):

| Date | Stop code | Meaning |
|---|---|---|
| 11-26 (two), 12-05, 12-09 | 0x1E | a kernel exception (access violation, illegal instruction) |
| 11-26 | 0xFC | an attempt to execute memory marked no-execute |
| 11-29 | 0xEF | a critical process died |
| 12-04 | 0x7F | a trap in kernel mode (double fault) |
| 12-05 | 0x119 | the video scheduler's internal error |
| 12-10 | 0x3B | a system service exception (fail-fast) |
| also | 0x141, 0x193 (12-05, 12-07) | graphics watchdog reports, no stop |
| 11-26, 11-30, 12-04, 12-05 | none | a stop with no dump written |

Seven different codes in unrelated parts of the system, all under load, is the pattern of memory corruption or an unstable processor, not of one bad driver.

**The PC** (read 2026-12-10 03:22): Intel i9-13900K, microcode 0x12F (Intel's current fix for the 13th-generation voltage fault), ASRock Z790 Lightning WiFi, BIOS 12.01 of 2025-09-23. Memory: three modules of two makes, two 16 GB Kingston (Essencore KD5AGUA80-76B360G) on one channel and one 32 GB Corsair (CMK32GX5M1B5200C40) on the other, 64 GB, all run at 5200 MT/s and 1.40 V; their standard (JEDEC) speed is 4800. Two modules on one channel with a single one on the other, mixed makes and ranks, above the standard speed: the memory is the likeliest cause. The processor cannot be ruled out (a 13900K that degraded before the microcode fix stays degraded). NVIDIA driver 32.0.16.1088 (2026-07), AMD 32.0.21045.29003 (2026-11). WSL has no memory cap (it may take half the memory).

The dumps (`C:\Windows\Minidumps`) need administrator rights to read, so the faulting modules were not named.

## Record

- Sources: the System and Application logs (Kernel-Power 41, WER-SystemErrorReporting 1001, Windows Error Reporting), Win32_PhysicalMemory, Win32_Processor, Win32_BIOS, the processor's microcode revision in the registry.
- Limits: no memory test has been run; the dumps were not analysed.

## Leads to

[[projects/drone/problems/S9-programs-crash-on-this-pc-under-load|S9]]: the owner's part (the memory at its standard speed, a memory test, the dumps read as administrator) is on the hardware work order. The software part is done: `tools/heavy_guard.py` runs heavy jobs one at a time with 16 GB of memory free, and agents are told to use it (`wiki/AGENTS.md`).

## Links

- Index: [[projects/drone/findings/findings|all findings]]
