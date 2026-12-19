---
title: >-
  H18: The rear left propeller slipped on its motor
category: projects
tags: [drone, problem, bench]
node: problem
id: H18
area: bench
status: done
track: hardware
sources:
  - "conversation"
created: 2026-12-19T22:34:30Z
updated: 2026-12-19T23:12:05Z
summary: >-
  The rear left propeller slipped on its motor
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# H18: The rear left propeller slipped on its motor

## Problem and evidence

2026-12-19, about 17:20: the owner turned the propellers by hand. Three took their motor's bell (the outer rim with the struts) with them; one turned by itself and the bell hardly moved. The owner had noticed it before and had flown with it. About 17:30 the owner tightened its nut, and it took the bell with it again.

**Which one: the rear left** (motor 2, counterclockwise), seen with the camera end away. The owner called it back right, which is where it sits in their photos, with the GPS at the top. Photo: `build-photos/2026-12-19_evening_slipping-propeller-rear-left.jpg`, beside the same mesh and orange lead as in the photo from above.

**The logs fit it, since the first flight** (`data/flight-review-2026-12-19/rear_left.py`, 30 flights from 2026-12-11 on). Seconds during which a motor was ordered to over 95% before the kill:

| Front right | Rear left | Front left | Rear right |
|---|---|---|---|
| 0.3 | **44.1** | 10.9 (nearly all on 2026-12-19) | 0.0 |

- In flights 8, 11, 18, 22 and 26 the drone turned left at 190 to 290 degrees a second while the rear left was at full. That motor's reaction turns the drone to the right, so it was not pulling.
- In the two take-offs of 2026-12-19 ([[projects/drone/problems/H17-the-first-automatic-take-off-tipped-onto|H17]]) it was at full for about 3 seconds each time.

**The flight after the nut was tightened** (2026-12-19, 17:42, in the dark, hard floor, battery 11.3 V at the start; `sim/flights/real/field_2026-12-19_nolift/`, not in git): it leaned left again, 21 degrees at 3 s, thrashed about and did not climb; it did not spin round. Killed after 36 s.

| Amps at full order, worked out from the battery current (`amps_each.py`) | Front right | Rear left | Front left | Rear right |
|---|---|---|---|---|
| 16:52, rear left loose | 16 | **0** | 0 | not to be told, hardly used |
| 17:42, rear left tightened | 13 | **8** | **1 (0 to 5)** | not to be told, hardly used |

- **The tightening cured the rear left.**
- **The front left has the same fault, as far as the log can show.** From 8 to 24 s the drone stood flat and still with the front left ordered to full and the others at 0.0 to 0.4: no push at all, 4.4 A for the whole drone.
- **That motor turns, and fast:** the motion sensor carries a steady hum while only its order is steady (`hum.py`). Followed from the run-up it comes to about 285 turns a second, 17,000 a minute (`ridge.py`; the hum is folded by the 200 samples a second, so this rests on following it without a break). Fast with hardly any current and no lift: the propeller is not being driven, or is on upside down. The motor and its speed controller look sound.
- The figures are fits to a rough model; on flight 34 the same fit cannot tell the motors apart.

**What it does not explain by itself:** the first lean to the left on 2026-12-19 began with the front left ordered highest and the rear left at a third. In the tipping model a dead rear left alone does not give that lean; a weak front left does, and so, less well, do both left ones. So the front left is to be tried in the same way.

**Why it slipped:** tightening the nut cured it by hand, so the nut was not clamping the hub hard enough. Why not is not known. Possible: too little thread in the nut (in the photo the shaft's end is only level with the top of the nut, so the nylon ring has little thread to hold); the nut reaching the end of its thread before the hub is tight; oil or dust on the hub; the crash that ended flight 34; the propellers taken off and fitted again on 2026-12-19. It was seen before that day, so the fitting is not the first cause. On a motor that turns counterclockwise an ordinary thread should tighten itself.

The motors, expected to be Lumenier FX2206-13: 2000 KV, 2 to 3S, 13 A for 180 s, 32 g, for 5-inch propellers; discontinued, no manual found; the shaft is 5 mm on one shop's page and 3 mm on another's: https://www.fpv24.com/en/lumenier/lumenier-fx2206-13-2000kv-motor, https://rcdude0226.wixsite.com/aerial-drones/product-page/fx2206-13-2000kv. On nuts: https://oscarliang.com/propeller-shaft-adapter-nuts-cw-ccw/ (all read 2026-12-19).

## Fix

**Now the front left:** take its propeller off, look that the raised writing is up and the hub is whole and clean, put on a new clockwise propeller and a new lock nut, with a washer if the nut runs out of thread, and tighten it as the rear left was.

At each corner, battery out: hold the bell, tighten the nut, then try hard to turn the propeller against the bell. If it still slips with a tight nut: a thin washer under the nut. If the nut turns by finger: a new lock nut. If the threaded end turns and the bell stays: the bell is loose on its shaft, a new motor. No setting can mend it.

## Test and pass mark

No propeller moves against its bell by hand, before and after a flight. In the next log no motor stands at over 95% for more than half a second in the take-off, and the drone does not turn against its order.

## History

- 2026-12-19, about 17:20: found by the owner; looked for in all flights.
- 2026-12-19, about 18:00: the owner worked on the front left propeller's seat and nut ("might have been slipping"). Not yet flown.
- 2026-12-19, about 17:50: the owner looked at the front left propeller: writing up, the higher edge leads clockwise, it takes the bell with it by hand. So not upside down and not the wrong hand; slipping under power is what is left to try, with a marker line over nut, hub and bell.
- 2026-12-19, 17:42: flown; rear left cured, front left not pulling.
- 2026-12-19, about 17:30: the owner tightened the nut. Afterwards they report that all four propellers grip their motors. Not yet flown.
- 2026-12-19, 18:04: flown, all four motors pull alike, none near full order in the take-off ([[projects/drone/findings/finding-272-the-first-automatic-take-off-hover|finding 272]]). To be watched: the grip by hand before and after each flight.
