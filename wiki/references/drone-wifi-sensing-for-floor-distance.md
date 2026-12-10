---
title: >-
  Wi-Fi on the Pi 4 for floor distance: what Wi-Fi sensing measures, why it does not give a height above ground, and what to use instead
category: references
tags: [drone, wifi, csi, nexmon, height, altitude, ranging, research, feasibility]
sources:
  - conversation:2026-12-10
  - https://github.com/seemoo-lab/mobisys2018_nexmon_channel_state_information_extractor
  - https://ar5iv.labs.arxiv.org/html/1505.03446
  - https://ar5iv.labs.arxiv.org/html/2301.00250
  - https://arxiv.org/html/2505.21216v1
  - https://www.mdpi.com/2504-446x/8/1/15
created: 2026-12-10T00:00:00Z
updated: 2026-12-10T00:00:00Z
summary: >-
  Wi-Fi sensing on a Pi 4 (nexmon channel state information) detects changes such as a person moving, after subtracting the static background that includes the floor. Its range resolution at 80 MHz is about 3.75 m, far coarser than a 2 m height, and no source estimates height above ground from Wi-Fi. Not feasible as a floor-distance sensor; the build's height options are the barometer, height from the picture and, if the owner chooses, a downward range sensor.
provenance:
  extracted: 0.4
  inferred: 0.5
  ambiguous: 0.1
base_confidence: 0.5
lifecycle: draft
lifecycle_changed: 2026-12-10
---

# Wi-Fi on the Pi 4 for floor distance

> Researched 2026-12-10 from search summaries only (none of the pages was read in full) plus physics from background knowledge, marked as such. The question came in a pasted block that also held a transcript from another chat; **that transcript's claims were not taken as true** and are checked in the table. Height problem and its options: problem F4 and [[references/drone-close-follow-height-and-distance-research]]; the other GPS-free sensing options: [[references/drone-gps-free-sensing-explained]].

## Short answer

**Not feasible as a floor-distance sensor.** Wi-Fi sensing detects change, its range resolution is far coarser than a 2 m height, and no source shows a height above ground from Wi-Fi. Nothing here changes how the build holds height.

## What the pasted transcript says, checked

| Claim | Check |
|---|---|
| A Pi 4 (BCM43455C0 chip) can capture channel state information (CSI) with the nexmon_csi firmware patch, up to 80 MHz at 5 GHz | The nexmon_csi project lists the Pi 3B+ and 4 with up to 80 MHz (search summary); a nexmon paper says 80 MHz gives up to 242 subcarriers (general figure, not Pi-specific) |
| It has one antenna, so it gives a motion trace, not a direction or a skeleton | Not confirmed: the one example configuration found uses one stream and one core. Plausible, unverified |
| Capture mode takes over `wlan0`, so you need Ethernet; you need a separate transmitter | Not checked; plausible. The Pi on the drone has no Ethernet in flight |
| The sensing works by subtracting the static background and watching what changes | General Wi-Fi sensing practice; the transcript's own step 4 says it |
| Trained models "usually break when you move furniture or switch rooms" | The CMU pose work trained in one room (below) |
| Through-wall pose from Wi-Fi exists | Yes: CMU's DensePose from WiFi uses three transmitters and three receivers, realised as two three-antenna routers, and a trained model |

## Why it does not give a floor distance

1. **The floor is background.** Through-wall sensing subtracts everything static and keeps only change. A floor, a wall and a tree are exactly what it removes.
2. **Resolution.** A delay profile from CSI resolves paths whose lengths differ by about the speed of light divided by the bandwidth: **3.75 m of path length at 80 MHz** (background knowledge). For a signal that goes down to the floor and back that is about 1.9 m of height, roughly the height itself. Super-resolution methods can do better than this in good conditions, but they need many antennas and a clean signal and are fragile; the Pi has one antenna. A floor bounce differs from the direct path by roughly twice the product of the two antenna heights over their separation; with a ground transmitter 1 m up, 10 m away, and the drone at 2 m, that is about 0.4 m (my arithmetic, assumed geometry). It cannot be separated from the direct path.
3. **Bandwidth is the cost of precision.** A radar altimeter measuring height to 10 cm needs about 1.5 GHz of bandwidth (the same relation for a round trip, background knowledge) and is a purpose-built radio. A Wi-Fi chip cannot transmit and listen at once and gives no control of the waveform.
4. **Stitching channels gets close for direct paths only.** MIT and CMU's Chronos hopped across many Wi-Fi channels to emulate roughly 1 GHz and reported 0.47 ns median time-of-flight error in line of sight (about 14 cm) and 0.69 ns without (about 21 cm), on Intel cards. That is the distance between two devices, not to the ground, and a drone's distance to an access point is not its height. These are the authors' own figures.
5. **No source for it.** The nearest work is 3D indoor localisation of drones with CSI captured by an ESP32 on the ground, described as an open problem, and an indoor scheme that takes height from a barometer and uses signal strength fingerprinting only for the horizontal position. No paper estimating height above ground from Wi-Fi was found.
6. **A moving receiver breaks the idea.** Wi-Fi sensing assumes a fixed transmitter and receiver and a static room; a flying receiver changes every path (inference).
7. **Practical costs.** A transmitter at a known place on the ground, the Pi's Wi-Fi taken out of normal use, and 2.4 GHz shared with the radio-control receiver (use 5 GHz).

## Follow-up: could the floor bounce's delay be tracked as the height changes? (owner's question, answered 2026-12-10)

The idea is sound in principle and is what a radar altimeter does: the floor path's delay depends on height, and a change of a few centimetres turns the phase of that path (the wavelength at 5 GHz is 6 cm), which is how Wi-Fi sensing sees breathing (background knowledge). It fails here for these reasons. The signal's speed is the speed of light and does not change; what could be measured is a delay.
1. **No absolute delay.** The transmitter and receiver clocks are not shared, so the receiver gets only the differences between paths within a packet, not a flight time (Chronos had to remove hundreds of nanoseconds of packet-detection delay).
2. **The floor path cannot be separated.** The delay bins are 12.5 ns at 80 MHz. A floor bounce in a typical geometry arrives about 1 ns after the direct path (0.4 m in the worked example above); even in a radar-like layout a 2 m echo is about 13 ns, one bin wide and next to the direct path's peak.
3. **One measurement, several unknowns.** The path difference is about twice the product of the two antenna heights over their separation, so it depends on the router's height and distance and on the ground's reflectivity, not only on the drone's height. With the router 1 m up and 10 m away, a 1 m horizontal step changes the path difference by 3.6 cm, the same as a 0.18 m height change (my arithmetic, assumed geometry); the drone moves sideways far more than it changes height.
4. **A moving receiver changes every path,** so nothing is steady for the software to subtract, and the floor's change is mixed with the trees' and the router's. Under trees there are many echoes, and the floor's is not special.
5. **A radar-like layout** (a transmitter and a receiver both on the drone) would fix the geometry, but needs two coherent radios; the Pi's chip cannot transmit and listen at once, and a second chip does not share its clock.

## Follow-up: is a router needed, and what about sending packets down and timing the echo? (owner's questions, answered 2026-12-10)

- **No router is needed.** The receiver measures the channel from the known training symbols at the start of every Wi-Fi frame, so any device that transmits Wi-Fi frames will do: an access point's beacons, a phone hotspot, a second Pi or USB adapter, an ESP32. The Pi does not have to join the network. It must be a separate sender: the Pi's own chip cannot send and listen at once, and one report says its chip does not support frame injection in this mode (search summary). A relay adds nothing.
- **Sending down and timing the echo is radar,** and it is the cleanest version of the idea (inference): a second small Wi-Fi device on the drone as the transmitter and the Pi as the receiver, a few centimetres apart. It also fixes the clock problem, because the direct leakage between the two antennas arrives first and acts as the time reference for the echo. It still fails on the build's hardware:
  1. **Resolution:** a 2 m echo arrives about 13 ns after the leakage, about one 12.5 ns bin at 80 MHz.
  2. **Leakage swamps the echo:** with the antennas 5 cm apart the direct path loses about 20 dB and a 4 m round trip with a floor bounce about 68 dB, so the echo is about 50 dB weaker (my arithmetic, assumed values) and sits at the noise floor of a receiver whose gain is set by the leakage.
  3. **The antennas are not directional:** the transmitter lights up the trees and ground in every direction, not only the floor.
  4. **Grass, leaves and wet ground** make the floor a poor, variable reflector.
- **What would be needed:** directional downward antennas, a second radio, and more bandwidth than the chip's 80 MHz, or phase tracking of a cleanly isolated echo. That is a research experiment with extra parts, while a few-dollar laser or ultrasonic distance sensor does the job and is also a new part.

## What the build uses instead

The barometer with GPS; **height from the picture** (problem F4: in simulation the drone held 2 m within 0.3 m while its height reading drifted 0.8 m, finding 84); and the owner's call, a downward range sensor, which PX4 documents for holding height over the ground and which reads badly over uneven ground such as trees. A mounted radar or time-of-flight altimeter would be a new part, outside the no-added-sensors rule.

## Where Wi-Fi sensing could be of interest (inference, not recommended)

It detects people moving between a fixed transmitter and receiver, which resembles finding the person in the hide-and-seek checkpoint, but needs two fixed units on the ground and a trained model for each place; it does not fit a moving drone.

## History

- 2026-12-10: page made on the owner's question about using the Pi's Wi-Fi to find the ground.
