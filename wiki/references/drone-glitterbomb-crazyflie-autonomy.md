---
title: >-
  Small autonomous drones in Glitter Bomb 5.0: what they do, how autonomous they are, how they fit
category: references
tags: [drone, crazyflie, indoor, autonomy, micro-drone, reference]
sources:
  - conversation:2026-12-06
  - https://www.youtube.com/watch?v=iWeu2dxHRDg
  - https://www.bitcraze.io/products/crazyflie-2-1-plus/
  - https://www.bitcraze.io/products/multi-ranger-deck/
  - https://www.bitcraze.io/products/flow-deck-v2/
  - https://www.bitcraze.io/documentation/repository/crazyflie-firmware/master/userguides/app_layer/
  - https://www.bitcraze.io/documentation/repository/crazyflie-firmware/master/functional-areas/sensor-to-control/commanders_setpoints/
  - https://www.bitcraze.io/documentation/repository/crazyflie-firmware/master/functional-areas/sensor-to-control/state_estimators/
  - https://www.bitcraze.io/documentation/system/platform/
  - https://www.bitcraze.io/products/ai-deck/
  - https://github.com/bitcraze/aideck-gap8-examples/blob/master/docs/examples/nanocockpit/pulp-frontnet.md
  - https://www.bitcraze.io/category/ai-deck/
created: 2026-12-06T00:00:00Z
updated: 2026-12-06T00:00:00Z
summary: >-
  The flying drones in Mark Rober's Glitter Bomb 5.0 are Bitcraze Crazyflie micro-quads (about 29 g, 15 g recommended payload) running his own code inside the flight firmware. What the frames show, what Bitcraze documents, how reactive the autonomy is, and how the load fits.
provenance:
  extracted: 0.6
  inferred: 0.3
  ambiguous: 0.1
base_confidence: 0.6
lifecycle: draft
lifecycle_changed: 2026-12-06
---

# Small autonomous drones in Glitter Bomb 5.0

> Source: Mark Rober's "Car Thieves vs the Almost Final GlitterBomb 5.0" (18:20, https://www.youtube.com/watch?v=iWeu2dxHRDg), watched frame by frame on 2026-12-06, plus Bitcraze's own pages read the same day. The frames below are from that third-party video, kept for private reference. Delete `references/glitterbomb-5-frames/` before the repo is shared.
> The eight caption transcripts the owner downloaded are in `B:\AuxCoding\VideoToText-main\transcripts\`. Only this video has drones; the 6.0 recap lists "fly" as one of the earlier box designs.

## Short answer
- **The drone is a Bitcraze Crazyflie** (a 2.x model; the exact version is not visible). The proof is on screen: his editor shows the file path `bitcraze > crazyflie-firmware > examples > app_hello_world > src > hello_world.c`. The video description and captions name no drone.
- **What they do in the video:** the drones leave the box when the lid is lifted (the video does not say how many), fly around the room holding a set distance from the ceiling, and trickle glitter from a small pouch hung underneath. He says they move to a different part of the room when someone approaches.
- **Autonomy:** reflexive and rule-based, running on the drone itself with no computer or camera link. Hold a height, react to distance readings, wander. Nothing in the frames shows mapping, route planning, vision, or drones talking to each other.
- **How it fits:** the platform is built for this. 29 g, a 15 g recommended payload, a 168 MHz microcontroller that already runs the flight loop, and distance sensors that weigh 2.3 g for five. His added code is a handful of branches.

## Which drone
| Evidence | Where |
|---|---|
| Editor path names Bitcraze, `crazyflie-firmware`, `app_hello_world` (Bitcraze's template for custom code on the drone) | frame 4:32, below |
| Four-motor quad small enough to sit in two hands, blue LEDs, a board stacked on top | frames 4:30 and 4:37 |
| A USB radio dongle with a long antenna plugged into the laptop next to it | frame 4:30 |
| Bitcraze's 2.1 product page now redirects to the 2.1+ page | page read 2026-12-06 |

Version (2.0, 2.1 or 2.1+) and which decks are fitted cannot be told from the frames. The board on top looks like an expansion deck; whether it is Bitcraze's Multi-ranger deck is my guess from his "proximity sensors" line and the code's use of an upward distance.

## What the video shows

### The drone on his bench, about 4:30
He says the plan was to hack mini drones and rewrite their code so they fly without a link to a computer.

![[gb5_0430_drone-on-bench.png]]

### Size, about 4:37
He holds one between his fingertips. The laptop behind shows a CAD model.

![[gb5_0437_drone-in-hands.png]]

### The code, about 4:32
Read from a blurry frame, so only the legible parts are described. The names `up`, `target_distance_from_ceiling`, `hoverFly`, `hover_z` and `baro_id` are legible; units are not.
- A chain of branches on a value called `up` (the upward distance reading).
- If `up` equals 32766 it prints "undefined height" and holds a fixed height value (`hover_z`, which reads 0.37).
- If `up` is greater than `target_distance_from_ceiling`, the command is proportional to the difference (comment: `//glitter`); if smaller, the mirror case; otherwise it prints "just hovering".
- An outer fallback labelled "barometer mode".
- Reading: a proportional height hold relative to the ceiling, with fallbacks. My interpretation, not stated by him.

![[gb5_0432_code-upper.png]]

![[gb5_0432_code-lower.png]]

### The decoy box and its doors, about 4:44 to 4:48
He says lifting the lid lowers two doors and the drones wake and take off. The frames show a decoy retail-style box and a hinged door with glitter on it. How the drones are woken is not shown.

![[gb5_0444_decoy-box-doors.png]]

![[gb5_0448_door-with-glitter.png]]

### Flying with the glitter pouch, about 4:52 and 4:56
A small film pouch hangs under the drone in a clear plastic holder, with a tape tab on top, and glitter trickles out of the bottom tip. The same kind of drone is shown in a living room and a kitchen. How the pouch opens is not shown.

![[gb5_0452_drone-with-glitter-pouch.png]]

![[gb5_0456_drone-pouch-kitchen.png]]

### The proximity test, about 5:00 to 5:11
He says that if the proximity sensors register someone approaching, the drones fly themselves to a different part of the room. The frames show a staged scene: a person walks toward the camera in an apartment with a high wooden-beam ceiling, swings a broom, then a fly swatter up at the ceiling while glitter specks fall. The avoidance itself is not visible in the frames I sampled. The swatter pointing at the ceiling fits drones parked near it; that link is my inference.

![[gb5_0500_person-approaches.png]]

![[gb5_0503_broom-swing.png]]

![[gb5_0508_swatter-at-ceiling.png]]

![[gb5_0511_glitter-specks-falling.png]]

## What a Crazyflie can do (Bitcraze's pages, read 2026-12-06)
| Item | Value | Source page |
|---|---|---|
| Takeoff weight (2.1+) | 29 g | 2.1+ product page |
| Size, motor to motor | 92 x 92 x 29 mm | 2.1+ product page |
| Max recommended payload | 15 g | 2.1+ product page |
| Flight time, stock battery | 7 minutes; charging 40 minutes | 2.1+ product page |
| Main processor | STM32F405, Cortex-M4, 168 MHz, 192 kB SRAM, 1 MB flash | 2.1+ product page |
| Radio and power processor | nRF51822, Cortex-M0, 32 MHz, 16 kB SRAM, 128 kB flash | 2.1+ product page |
| On-board sensors | BMI088 accelerometer/gyro, BMP388 pressure | 2.1+ product page |
| Radio | 2.4 GHz; over 1 km line of sight with the Crazyradio PA | 2.1+ product page |
| Expansion | decks on top and bottom | 2.1+ product page |
| Multi-ranger deck | 5 x VL53L1x time-of-flight sensors: front, back, left, right, up; up to 4 m; 2.3 g; 35 x 35 x 5 mm; sits on top | Multi-ranger page |
| Flow deck v2 | VL53L1x height sensor + PMW3901 optical-flow sensor; up to 4 m; 1.6 g; 21 x 28 x 4 mm; sits underneath | Flow deck page |

- The older 2.1 is listed at 27 g in a search snippet of its datasheet; the PDF could not be read by tools.
- **Firmware is meant to be changed.** Bitcraze says you can flash new firmware over the radio, and the app layer lets your own C code run inside the flight firmware (its page calls the feature experimental).
- **Commands on board:** setpoints per axis (absolute or velocity), and a high-level commander that generates takeoff, go-to and land moves inside the firmware. If setpoints stop arriving, the low-level commander levels the drone and then cuts the motors.
- **Estimators:** the default complementary filter gives attitude and altitude; the Extended Kalman Filter is used with the Flow deck, Loco, Lighthouse and motion-capture decks to get position and velocity.
- **Stated limits:** the Multi-ranger "provides sensor data only"; no collision avoidance or obstacle reaction is on by default. Bitcraze's estimator page does not mention the Multi-ranger.

## How much autonomy
| Behaviour | Evidence | Status |
|---|---|---|
| Take off when the lid comes off | His narration and the doors frames | Narration only; wake-up path not shown |
| Hold a set distance from the ceiling, with a barometer fallback | The code on his laptop | Seen in a frame (blurry) |
| Fly with no computer link | His narration; code is an app-layer example | Narration, consistent with the code path |
| Move away from approaching people | His narration; staged swatter test | Narration; not seen working |
| Wander the room while dropping glitter | Narration and the pouch frames | Pouch seen; wandering path not seen |
| Mapping, route planning, vision, drone-to-drone coordination | No sign anywhere | Not shown |
| Return to base or recharge | No sign | Not shown |

My reading: every behaviour is a short reaction to a distance or height reading. That is far simpler than navigating a house, which fits a 168 MHz chip and a small code budget. Treat it as an estimate of his design, not a statement he made.

## How it fits on such a small drone
- **Weight budget:** Bitcraze recommends up to 15 g of payload. If both decks were fitted (2.3 g + 1.6 g = 3.9 g), at most about 11 g is left for the pouch, its holder and the glitter. That is an upper-bound estimate: the pouch and holder weights, the deck set and the extra battery drain are all unknown.
- **No extra computer:** the behaviour runs on the flight processor next to the flight loop. No companion board, no camera, no radio link needed in flight, which is what keeps the mass down.
- **Sensing is tiny:** five time-of-flight chips on a 2.3 g board cover four sides and the ceiling.
- **Control is light:** proportional height control and a few comparisons. The example app config on Bitcraze's page uses a stack size of 300 (units not stated).
- **Cost of the payload:** flight time is 7 minutes stock (Bitcraze); the video gives no flight time, and none with the pouch is documented.

## Not known
- Exact Crazyflie version, decks, battery, and whether any part of the airframe was changed.
- How the box wakes the drones and how the pouch opens.
- How many glitter grams a drone carries, and how long it flies loaded.
- How well the drones did in thieves' homes. In the footage I sampled the box's four phone cameras showed, but no drone appeared.

## Coverage of this check
- Sampled: 3:30 to 6:00 at 30 s steps (3 to 4 s steps from 4:25 to 5:11), and 6:50 to 8:50 at 4 to 12 s steps. Not sampled: 0:00 to 3:30, 6:00 to 6:50, and 8:50 to the end. A mid-roll ad broke one sweep, which I redid.
- Drones appear only in the design explainer, about 4:24 to 5:12. Short appearances in the unsampled stretches or between samples could be missed.
- Bitcraze figures are from the 2.1+ product page; none were measured here.

## Compared with this project (2026-12-06)
Project figures are from `STATUS.md`, `docs/STAGED_PLAN.md` and [[synthesis/drone-qav250-verified-build-2026-11]]; Crazyflie figures are from the sections above.

| | Glitter Bomb 5.0 drone (Crazyflie 2.x) | This project (QAV250, Pixhawk 6C Mini, Pi 4) |
|---|---|---|
| Weight | 29 g (2.1+) | about 680-700 g with Pi 4 and AI Camera on a 3S 1500 mAh pack (estimate from the 2026-11 research; the 1800 mAh pack is not weighed yet) |
| Size | 92 mm motor to motor | 250 mm class frame |
| Carries | up to 15 g recommended: sensor decks and a glitter pouch | Pi 4, AI Camera, GPS, receiver, battery |
| Flight time | 7 minutes, stock battery (Bitcraze) | about 5-7 minutes expected (estimate; not flown) |
| Where the behaviour runs | one STM32F405 (168 MHz, 192 kB RAM) runs the flight loop and his app | PX4 on the Pixhawk flies; the C++ node on the Pi 4 (1.5 GHz, 4 GB) sends Offboard commands over MAVLink |
| What it senses | distance chips (five on a 2.3 g deck): a number per direction | a camera (Raspberry Pi AI Camera), plus GPS and the flight controller's sensors |
| Behaviour | hold distance from the ceiling, wander, move away from people (narrated) | find a person, tell the one in the blue shirt from others, keep them centred by yaw, later follow slowly |
| Where the error signal comes from | a distance reading straight off a chip, no processing | pixel offset of an identified person, after detection (9.7 FPS at 320 px in the C++ pipeline on the Pi 4, bench, 2026-12-05) |
| Setting | indoors, still air, no GPS | outdoors, wind, GPS, pilot's Offboard switch |
| Status | seen flying on video | not flown: per `STATUS.md` the first props-off power-up is still a next action; simulation only, on PX4's stock x500 model |

- **What matches:** both are small proportional loops. His climb or descent command scales with the distance error from a ceiling target; the project's yaw rate comes from horizontal pixel error and forward speed from box-height error (`docs/STAGED_PLAN.md`, Stage 0). Both handle missing data on purpose: his code holds a fixed height when the distance reading is invalid; the node's lost-target timers (0.5 s and 3 s) and safety state machine end in a hover (10 of 10 kill tests in simulation).
- **What does not shrink:** perception. His drone's input is a number from a chip. This project's input is a particular person found in video, which is what the Pi 4, the camera, their power converter and an airframe big enough to carry them are for. By the estimate above the project aircraft is roughly 24 times heavier (680-700 g against 29 g). The glitter drone's "avoid people" is a distance reading; it does not recognise anyone.
- **Setting:** the glitter drones fly indoors in still air. The project's aircraft will fly outdoors, and its own estimate already notes little wind margin at 680-700 g.
- **The smaller route with vision exists, but it is a different project.** Bitcraze's AI deck (GAP8, 8+1 RISC-V cores, a 320 x 320 monochrome camera, 4.4 g, 30 x 52 x 8 mm; https://www.bitcraze.io/products/ai-deck/) has a PULP-Frontnet example that estimates a person's position and facing from each frame and sends it to the Crazyflie over a serial link. Its page says:
  - it was trained on a person moving in a room and works less well in other settings;
  - the Crazyflie firmware does not use the estimate (an app has to);
  - it gives no measured network frame rate.
  The only size and speed Bitcraze publishes for an on-board network is NanoFlowNet, an optical-flow network (170,881 parameters, 160 x 112 greyscale, 5.57 FPS), not a person detector. The README adds that GAP8's Autotiler can no longer be downloaded after GreenWaves went into liquidation in 2025, so some examples can only be built by someone who already has it. Nothing on the page suggests it can pick out one person by clothing, which is what the project's blue-shirt target needs. The project's earlier research also found the Crazyflie line uses its own radio protocol rather than MAVLink and cannot carry a Pi 4 (even the Brushless variant's listed 40 g payload; see [[references/drone-kits-and-platforms-compared]]).
- **Going lighter inside this project's design** would mean dropping the Pi 4-only rule: the earlier research priced a Pi Zero 2 W with the AI Camera at about 51-56 g ([[references/drone-small-airframes-and-light-compute]]). That is the owner's decision.

## Related
- [[projects/drone/drone-project-overview]]
- [[references/drone-small-airframes-and-light-compute]]
- [[references/drone-vision-tracking-landscape]]
- [[references/drone-kits-and-platforms-compared]]
- [[concepts/flight-firmware-and-companion-control]]
