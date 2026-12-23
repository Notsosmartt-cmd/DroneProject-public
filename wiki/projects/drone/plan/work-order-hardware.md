---
title: >-
  The hardware work order: what needs the owner's hands
category: projects
tags: [drone, plan]
node: plan
id: work-order-hardware
status: current
replaces: "the hardware lines of the single work order of 2026-12-09"
sources:
  - "conversation:2026-12-12"
  - "conversation:2026-12-09"
created: 2026-12-10T04:41:44Z
updated: 2026-12-18T20:41:03Z
summary: >-
  The ordered list of open work that needs the drone, the camera, a tool, a purchase or a flight. No agent plan includes these; each line says which software it unblocks.
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# The hardware work order

**Status:** current. Parent: [[projects/drone/plan/work-order|the work order]] (the rules). The other list: [[projects/drone/plan/work-order-software|the software work order]]. The physical state of every part is in Drone build tracker (live page).

Everything here needs the owner's hands. An agent may prepare for a line (a script, a checklist, a config) but never plans a round that waits on one.

| # | What | Problem | Software it unblocks |
|---|---|---|---|
| 1 | The AI Camera (here since 2026-12-11, taped on rolled 90 degrees left and level, see [[references/drone-camera-mount-as-built]]): the owner cannot move it, so the roll stays; then focus (turn the lens ring by hand while watching `tools/pi_camera_view/view.sh`), hold it firmly as it is (it stays level: [[projects/drone/plan/camera-mount-changes|what the mount changes]]), check that the bottom plate is not in its picture, the plate for the Pi, the GPS mount | [[projects/drone/problems/H5-the-camera-is-not-here-and-its|H5]] | [[projects/drone/problems/S5-the-cameras-noise-is-not-measured|S5]], [[projects/drone/problems/S6-the-cameras-own-detector-speed-is-not|S6]], [[projects/drone/problems/C12-camera-noise-above-the-renders-range|C12]], [[projects/drone/problems/D6-the-detector-misses-far-and-half-hidden|D6]]; then [[projects/drone/problems/F6-the-cameras-lens-its-tilt-and-the|F6]] below |
| 2 | ESC information and eventual measured hover data; the owner has no scale | [[projects/drone/problems/H2-esc-rating-weights-and-hover-time-are|H2]] | [[projects/drone/problems/F7-bare-props-close-to-the-wearer|F7]] and [[projects/drone/problems/H9-the-autopilots-height-settings-are-not-set|H9]] below |
| 4 | The kill test over the Pi's serial lead (the lead is fitted and passes both ways since 2026-12-18) | [[projects/drone/problems/H3-no-serial-lead-from-the-pi-to|H3]] | none (the node already reaches the Pixhawk through the PC) |
| 4a | The Pi on flight power: done 2026-12-19, two minutes of full load without a low-voltage flag; PM02 #2's voltage not metered (the owner's decision) | [[projects/drone/problems/H13-the-pi-has-not-run-on-flight|H13]] | none |
| 5 | Radio-loss, range and in-flight failsafe checks; the props-off checks again on PX4 1.18 | [[projects/drone/problems/H4-failsafe-and-range-checks-are-owed|H4]] | none |
| 6 | Prop guards: choose, buy, fit, weigh again | [[projects/drone/problems/F7-bare-props-close-to-the-wearer|F7]] | none in simulation; needed before the close follow is flown |
| 7 | Measure the camera's lens and tilt on the frame, and the wearer's exact height | [[projects/drone/problems/F6-the-cameras-lens-its-tilt-and-the|F6]] | the profile's values (`sim/flight_profile.json`), then the baseline again |
| 8 | The autopilot's height settings from the first hover log | [[projects/drone/problems/H9-the-autopilots-height-settings-are-not-set|H9]] | none in simulation |
| 10 | **Before more long runs:** the memory at its standard speed in the BIOS (XMP off, 4800 MT/s; or two matched modules only), then a memory test (the PC stopped again 2026-12-10 03:18 under load, finding 91) | [[projects/drone/problems/S9-programs-crash-on-this-pc-under-load|S9]] | fewer crashed sets and renders |
| 12 | Hand-flying practice in the simulator with the Pocket | [[projects/drone/problems/H7-hand-flying-practice-is-far-short-of|H7]] | none |
| 13 | The tests still owed on the physical Pi, when it is back on its cable; the first is whether the camera moved | [[projects/drone/problems/H11-tests-still-owed-on-the-physical-pi|H11]] | none in simulation; the Pi's final settings rest on tests 1 and 2 |
| 14 | The automatic take-off on the real drone, with no hover by hand first (the owner, 2026-12-15): load the frozen settings and the radio's file, the props-off checks, then one press outdoors ([[projects/drone/plan/one-button-takeoff|the one-button take-off plan]]) | [[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]] | none; it waits for [[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]] and [[projects/drone/problems/S29-the-radios-take-off-logic-exists-only|S29]] |
| 14a | The press outdoors again, with the softened GPS limits: it arms at the first try after 2 minutes, and the hover stays within 2 m for 20 s | [[projects/drone/problems/H16-the-press-met-a-moment-without-gps|H16]] | none |
| 14b | Before the next press: inspect the propellers and motors after the ground contact, then take off from a flat hard surface | [[projects/drone/problems/H17-the-first-automatic-take-off-tipped-onto|H17]] | none |
| 14c | Every propeller held by its nut: none turns against its motor's bell, by hand, before and after a flight | [[projects/drone/problems/H18-the-rear-left-propeller-slipped-on-its|H18]] | none |
