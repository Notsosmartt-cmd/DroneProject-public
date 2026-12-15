---
title: >-
  Finding 107: A second stop under Gazebo and Blender, in the hypervisor
category: projects
tags: [drone, finding, audit]
node: finding
id: 107
number: 107
status: recorded
sources:
  - "conversation"
created: 2026-12-10T22:32:41Z
updated: 2026-12-10T22:32:41Z
summary: >-
  A second stop under Gazebo and Blender, in the hypervisor
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Finding 107: A second stop under Gazebo and Blender, in the hypervisor

*Read from Windows' records after the restart at 17:29 on 2026-12-10.*

## What was found

**The stop:** 2026-12-10 13:36, bugcheck 0x20001 (HYPERVISOR_ERROR; parameters 0x11, 0x233f0b, 0x1005, 0xffffe70003205480), filed by Windows Error Reporting as an unhandled page fault inside the Intel hypervisor (`hvix64.exe`). The PC stayed down until 17:29. The hypervisor runs under WSL 2 and Windows' virtualization-based security; it faulted on its own memory, which a driver or a program cannot normally cause. This is the eighth different stop code on this PC since 2026-11-26 ([[projects/drone/findings/finding-091-the-pcs-crashes-come-under-combined|finding 91]]), the same pattern of memory or processor instability under load.

**Running at that moment**, all through `tools/heavy_guard.py`: the Gazebo round R021 (its second set, the look-alike world: PX4, Gazebo on the AMD card through WSL, the node) and the version 3.5 calibration render (two Blender processes on the NVIDIA card). Free memory at 13:35 was 30 GB (the render queue's own log), so the 12 GB check was met with room to spare: it was not a lack of memory.

**Both stops of the day had a Gazebo round and Blender together** (03:18 and 13:36). The same pairing also ran for about two hours between them without a stop (rounds R017, R013b and R020 beside the pilot render), so the pairing does not stop the PC every time.

**The settings were unchanged** (read 17:31): the three mixed modules still at 5200 MT/s and 1.40 V (standard 4800), microcode, BIOS 12.01. Intel's Extreme Tuning Utility is installed and its service runs at start-up; whether it applies a tuning profile could not be read without administrator rights.

## Record

- Sources: System log (WER-SystemErrorReporting 1001, Kernel-Power 41, EventLog 6008), Application log (Windows Error Reporting, bucket `HYPERVISOR_ERROR_Unhandled_PageFault_233f0b_IMAGE_hvix64.exe`), Win32_PhysicalMemory, the render queue's log of 13:34-13:35 and round R021's manifest.
- The minidump (`C:\WINDOWS\Minidumps\121026-13937-01.dmp`) needs administrator rights; no debugger is installed, so it was not opened.

## Leads to

- Agents: from 17:32 a Blender job also held the Gazebo lane (`--also gazebo`); at 19:00 the owner decided that renders and Gazebo rounds keep running side by side, so the guard no longer adds it (the option stays).
- The owner: [[projects/drone/problems/S9-programs-crash-on-this-pc-under-load|S9]], the BIOS memory speed, XTU at its defaults, a memory test.
