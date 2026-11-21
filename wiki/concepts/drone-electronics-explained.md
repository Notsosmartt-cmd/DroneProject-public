---
title: >-
  Drone electronics explained (Pixhawk, ESCs, power, cameras)
category: concepts
tags: [drone, hardware, pixhawk, learning]
sources:
  - conversation:2026-11-11
  - https://docs.px4.io/main/en/flight_controller/pixhawk6c_mini.html
  - https://ardupilot.org/copter/docs/common-autopilots.html
created: 2026-11-11T00:00:00Z
updated: 2026-11-12T00:00:00Z
summary: >-
  Plain answers to the owner's hardware questions from 2026-11-11: what Pixhawk is and why Holybro dominates, which flight controllers work, what ESCs and their ratings mean, why KV and battery voltage go together, why the builds use two power modules and servo extensions, upgrades without soldering, and AI Camera versus a standard Pi camera.
provenance:
  extracted: 0.6
  inferred: 0.35
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-11-11
---

# Drone electronics explained (Pixhawk, ESCs, power, cameras)

> Source: answers given to the owner on 2026-11-11, drawing on the research pages linked below. Numbers marked as estimates are the writing session's arithmetic.

## Pixhawk
- **Pixhawk is an open hardware standard, not a brand.** It started at ETH Zurich with PX4 and is now run by the Dronecode Foundation. It defines the processor, sensors and connectors, so PX4 and ArduPilot run on any compliant board.
- **Makers:** Holybro, CUAV, CubePilot (Cube), ARK Electronics (US-made), mRo, Drotek, ModalAI and others.
- **Why Holybro is everywhere:** it builds the reference boards PX4 develops against (Pixhawk 4, 5X, 6X, 6C), prices them low, sells complete kits, and ships through most US hobby stores.
- **The board doesn't have to be a 6C Mini.** It needs to run PX4 or ArduPilot (2 MB flash or more), use plug-in connectors (no solder pads), fit the frame, and be in stock. The 6C Mini ($177) was the cheapest board that met all four.
- **Alternatives:**
  - Pixhawk 6C (larger, about $167-190).
  - Pixhawk 4 Mini: works. It was the QAV250's original board and is plug-in. ArduPilot is active on it; PX4 last published v1.16. Worth it used only under about $100, since the one used listing found was $170.
  - CUAV and Cube boards: usually costlier.
  - Kakute H7 V2, Matek H743, SpeedyBee F405: cheap, but they have solder pads.
  - Avoid Pixhawk 2.4.8 clones.
- **Receiver input on the 6C Mini:** its RC IN is a 3-pin header that takes SBUS or PPM only. That's why the list uses a RadioMaster R86C (SBUS pins) and a female-female servo lead. ELRS (CRSF) would need a serial port; FlySky iBUS isn't supported by PX4.

## ESCs and ratings
- **ESC (electronic speed controller):** one per motor, between battery and motor. It has an amp rating (current it can carry) and a voltage rating (cell count, 3S, 4S...). Exceeding either overheats it.
- **"ESCs unconfirmed"** (used Lumenier QAV250 listing): the listing doesn't name them, and the photos show no readable label. The guess of 12 A SimonK, 2-4S, comes from Lumenier's 2015 kit; a past owner could have swapped them. That's why the plan flies 3S with a throttle cap.
- **Why the Lumenier and Holybro ratings differ:**
  - **KV times voltage sets motor speed.** A 2000KV motor spins to about 25,000 rpm on 3S (12.6 V full) and about 33,600 rpm on 4S (16.8 V), which draws much more current from the same prop.
  - The Lumenier (2206 2000KV, 12 A ESCs) was built for 3S.
  - The Holybro QAV250 (2207 1950KV, taller motors, 20 A BLHeli_S ESCs) was built for 4S and a 500 g payload.
  - **Rule:** the ESC amp rating must exceed the most current its motor and prop draw at the chosen voltage.
- **Swapping ESCs needs soldering on both quads.** The Lumenier's ESCs and motors are soldered. The Holybro's motors use bullet plugs, but its ESCs are soldered to the power board at the factory, and its spare ESCs are sold out. A hobby shop can do it for a fee.

## Power and wiring
- **Two power modules on the Lumenier build:**
  1. **The first powers the Pixhawk** (clean 5.2 V) and reports battery voltage and current for the low-battery failsafes. The Lumenier's PDB has no 5 V output; the Holybro kit already includes one (PM06 v2).
  2. **The second powers the Pi 4**, which needs up to 3 A at 5 V. The 6C Mini has only one power input.
  - A PM02 V3 is the only no-solder 5 V source found (XT60 both ends, a plug-in 6-pin cable); a cheaper BEC has bare wires.
  - Chain: battery → PM02 → PM02 → quad.
- **"Pi leads"** are 3DR MRC0202 cables, a 6-pin JST-GH plug on one end and separate 2.54 mm sockets on the other. One carries 5 V and ground from the second PM02 to the Pi's pins. One carries MAVLink serial from the Pixhawk's TELEM2 port to the Pi's UART pins. They replace soldering.
- **Servo extension leads** ($5): the ESC signal wires on a used quad were cut for the old flight controller's position and may fall short of the Pixhawk's output pins. The Holybro kit doesn't need them.

## Upgrades without soldering
- **Battery capacity:** yes, at the same cell count and plug. Bigger packs add weight, so gains are modest.
- **Battery voltage (3S to 4S on the Lumenier):** only with new motors and ESCs.
- **Motors:** the Lumenier's are soldered. The Holybro's swap only if the new motor has matching bullet plugs; most aftermarket motors have bare wires.

## Longer flights on the used Lumenier QAV250 (2026-11-12)
Baseline: about 700 g all-up on a 3S 1300 mAh pack, hover current about 9-13 A, so roughly 4-6 minutes. The figures below are the writing session's arithmetic (hover power rises with weight to the power 1.5, battery energy rises linearly, 80% of the pack used), not measurements.
- **Bigger 3S pack at the same plug (best lever, no soldering).** Tattu 3S 1800 mAh 75C XT60: 159 g, $22.69 ([ReadyMadeRC](https://www.readymaderc.com/products/details/tattu-1800mah-75c-3s-lipo-xt60)). That is +40 g and $3.10 over the 1300 mAh pack and gives about +25% flight time. A 2700 mAh 25C pack (194 g, 106 x 33 x 26 mm, [ReadyMadeRC](https://www.readymaderc.com/products/details/tattu-2700mah-3s1p-25c-xt60)) would give about +75%, but it was out of stock on 2026-11-12. Check the frame's battery bay and strap before buying a bigger pack; no frame spec was found.
- **Cut weight:** each 50 g saved is about +10%. The Pi 4 (about 46 g) stays, so look at cable length, mounts and spare parts left on the frame.
- **Props:** a two-blade or lower-pitch 5-inch prop may add a little. Unmeasured; low priority.
- **Fly gently:** hover and slow yaw at low throttle, calm air, set the cell count and capacity in QGroundControl and the battery failsafe so the pack lands at a safe voltage. Squeezing the last capacity out of a pack shortens its life.
- **Do not go to 4S** on the 2000KV motors and 12 A ESCs: speed rises by a third and current by much more.

## Checking the used quad's ESCs and motors when it arrives
The seller did not state them, so treat the 12 A SimonK ESC and FX2206-13 2000KV motor guess as unconfirmed. An ESC's amp rating cannot be read electronically; it comes from the label or from a measured current test. eBay's Money Back Guarantee reportedly covers items not as described even on a no-returns listing, so photograph everything and test within the first days (check the current terms).
1. **Nothing connected:** photograph ESC and motor labels (amps, firmware name, cell range; motor size and KV). Look for burnt or discolored parts, cracked arms, bent shafts, and the state of every solder joint and wire. Spin each motor by hand: smooth, no grit, no wobble. With a multimeter, the three phase pairs of each motor should read about the same, and no phase wire should connect to the motor body. A steady beep or about 0 ohm between battery plus and minus is a short: do not plug in a battery.
2. **Props off, powered through the PM02 and Pixhawk:** run the QGroundControl motor test at low throttle. Each motor must turn the way PX4's quad-X diagram shows, run smoothly, and sound like the others. If one is backward, two of its wires must be swapped (a solder job on this quad).
3. **Props on, quad strapped down (not held):** raise throttle in steps and read battery current from the PM02 in QGroundControl, or from an inline XT60 watt meter. Divide by four for current per motor. Rule of thumb (an estimate): per-motor current at the highest throttle you will fly should stay under about 70-75% of the ESC rating; for a 12 A ESC that is about 35 A total. If it is higher, cap `MPC_THR_MAX` or do not fly. After 60 seconds at hover throttle the ESCs should be warm, not too hot to touch.

## Upgrading ESCs and motors
- **Flight time:** neither raises it much. ESCs add safety margin; motors matter only if they are the wrong match for the prop and voltage.
- **On the Lumenier:** the ESCs and motors are soldered, and the ESC power leads go to the board, so a swap needs soldering (about 20 joints for four ESCs: two power and three motor wires each; the signal lead is a plug). No no-solder route was found. A hobby shop or maker space could do it; the fee was not researched.
- **Only worth doing** if the arrival tests fail. Otherwise the cheaper moves are the bigger pack and less weight; the next step up in margin is a different airframe (Holybro QAV250 with 20 A BLHeli_S ESCs, or the S500 V2).

## AI Camera versus a standard Pi camera
- **Raspberry Pi AI Camera** ($74.95): a Sony IMX500 sensor that runs YOLOv8n or YOLO11n on the camera, about 59 ms per frame at 640 input (about 16-17 FPS). The Pi only reads results.
- **Standard Camera Module 3** ($25-27): works with the same mounts and cables, but detection runs on the Pi 4's CPU.
  - The only published figure is about 3 FPS at 640 input, best case and overclocked. 320 input is unmeasured; the estimate is a few times faster, which may or may not reach the 5 FPS / 250 ms gate.
  - Fine for bench work, recorded video and slow yaw-tracking if the measured speed passes the gate. Risky for following.
- **Recommended:** the AI Camera, because the owner wants to keep the Pi 4 rather than move to a Pi 5. A Camera Module 3 is the cheaper start if the owner benchmarks first and accepts the risk.

## Related
- [[references/drone-parts-and-no-solder-assembly]]
- [[references/drone-onboard-ai-and-companion-computers]]
- [[synthesis/drone-qav250-verified-build-2026-11]]
- [[concepts/flight-firmware-and-companion-control]]
- [[projects/drone/drone-project-overview]]

## Sources
- [PX4: Pixhawk 6C Mini](https://docs.px4.io/main/en/flight_controller/pixhawk6c_mini.html)
- [PX4: discontinued autopilots](https://docs.px4.io/main/en/flight_controller/autopilot_discontinued)
- [ArduPilot: choosing an autopilot](https://ardupilot.org/copter/docs/common-autopilots.html)
- [Holybro: power module connector and wire rating](https://docs.holybro.com/power-module-and-pdb/power-module/connector-and-wire-rating)
- [Ultralytics: Sony IMX500](https://docs.ultralytics.com/integrations/sony-imx500/)
- [Q-engineering YOLOv8 NCNN table](https://github.com/Qengineering/YoloV8-ncnn-Raspberry-Pi-4)
