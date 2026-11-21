---
title: >-
  Drone categories, sizes and FPV basics
category: concepts
tags: [drone, fpv, hardware, learning]
sources:
  - conversation:2026-11-11
  - https://oscarliang.com/types-of-drones
  - https://holybro.com/products/x500-v2-kits
  - https://blog.uavmodel.com/hdzero-vs-walksnail-vs-dji-o4-digital-fpv-system-comparison-2026/
created: 2026-11-11T00:00:00Z
updated: 2026-11-11T00:00:00Z
summary: >-
  What each drone size class is for, how each copes with carrying a Raspberry Pi, what FPV is and which parts of it an autonomy build can skip.
provenance:
  extracted: 0.65
  inferred: 0.25
  ambiguous: 0.1
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-11-11
---

# Drone categories, sizes and FPV basics

> Source: retailer blogs, vendor pages and forums, read on 2026-11-11. Figures are rough. Items marked unverified could not be confirmed.

Prop diameter names the class. The owner's drone carries a Raspberry Pi 4 (about 46 g bare, 100-125 g with camera, regulator and mount), so payload is the first filter.

## Size classes

| Class | Typical use | Flight time | Carries a Pi? |
|---|---|---|---|
| **Tiny whoop** (1-2 inch, indoor) | Beginner indoor flying. BetaFPV Meteor65 Pro is 23 g; the Cetus Pro kit with goggles and radio is about $190-230 | 4-5 min | No. The Pi outweighs the whole drone |
| **Toothpick** | Light freestyle; described as fragile and not for beginners | Unverified | No |
| **Cinewhoop** (1.6-3.5 inch, ducted) | Filming indoors and near people | About 7-8 min on a 4S 850 mAh pack in one example | No |
| **3-inch** | Compact freestyle; frames $112-359, 139-199 g bare | 4-6 min | Barely, and it ends the under-250 g advantage |
| **5-inch** | The most popular freestyle and racing size | 3-8 min depending on how hard it is flown | Can lift it, but flights are short and crashes common |
| **7-inch long-range** | Efficient cruising; vendors claim 15-25 min on Li-ion packs | Claimed 15-25 min | Yes. The best FPV-style class for a Pi |
| **F450 / S500 / X500 class** (about 450-500 mm) | Development and payload platform. Holybro's X500 V2 claims about 18 min hover on 5000 mAh and has mounting holes for a Pi | About 12-18 min | Yes, easily |

Other facts:
- One builder put a Pi Zero on an F405 FPV-size frame: about 450 g and about 20 min (ArduPilot forum, March 2023).
- Cheap F450 clones are called overly flexible in an ArduPilot forum thread.
- Larger drones (10 inch and up, hex and octo) were not researched.
- A Pi pushes most of these over 250 g, which triggers FAA registration (see [[references/drone-rules-and-local-flying]]).

## What FPV is
FPV means first-person view: the pilot flies from the drone's camera through goggles, fully by hand.
- **Video systems:** analog is cheapest and has the lowest latency. Digital options are DJI O4, Walksnail and HDZero. One blog (low quality) gave latency of about 6-14 ms for HDZero, 18-35 ms for Walksnail and 25-45 ms for DJI. A full DJI O4 setup with goggles is about $700-830 per the same blog.
- **DJI in the US:** the FCC added DJI to its Covered List on 2025-12-22 (DroneDJ, April 2026), which blocks new product authorizations, so new DJI FPV gear may be hard to buy.
- **Radio link:** ExpressLRS is the common choice. An autonomy build still needs a radio for manual override and failsafe.
- **Acro mode** does not self-level, so the pilot supplies every correction. Angle mode self-levels. A GPS drone in ArduPilot's Loiter mode holds position by itself. This is why FPV drones are harder for a beginner than GPS drones; guides suggest 10 or more simulator hours before a real FPV flight.

## What an autonomy build can skip
Goggles, the video transmitter, the on-screen display and freestyle skill. The Pi camera is the vision source. The radio, GPS and a flight controller that can run ArduPilot or PX4 are not optional.

## Related
- [[concepts/flight-firmware-and-companion-control]]
- [[references/drone-kits-and-platforms-compared]]
- [[projects/drone/drone-project-overview]]
- [[references/drone-learning-path]]

## Sources
- [Oscar Liang: types of drones](https://oscarliang.com/types-of-drones)
- [Oscar Liang: best 3-inch micro FPV drones](https://oscarliang.com/best-3inch-micro-fpv-drone/)
- [Oscar Liang: cinewhoops](https://oscarliang.com/cinewhoop)
- [BetaFPV Cetus Pro kit](https://betafpv.com/products/cetus-pro-fpv-kit)
- [Holybro X500 V2 kits](https://holybro.com/products/x500-v2-kits)
- [HDZero vs Walksnail vs DJI O4 (blog)](https://blog.uavmodel.com/hdzero-vs-walksnail-vs-dji-o4-digital-fpv-system-comparison-2026/)
- [DroneDJ: DJI and the FCC](https://dronedj.com/2026/04/22/dji-fcc-us-launch-loss/)
- [ArduPilot forum: Pi Zero micro drone](https://discuss.ardupilot.org/t/how-to-build-a-pi-zero-micro-drone-with-the-matek-f405/98837)
- [ArduPilot forum: hardware to avoid](https://discuss.ardupilot.org/t/hardware-to-avoid-when-building-your-first-multirotor/114014)
