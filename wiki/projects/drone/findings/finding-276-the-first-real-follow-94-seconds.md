---
title: >-
  Finding 276: The first real follow: 94 seconds round the building, and what held it back
category: projects
tags: [drone, finding, audit]
node: finding
id: 276
number: 276
status: recorded
sources:
  - "conversation"
created: 2026-12-20T17:42:42Z
updated: 2026-12-20T17:42:42Z
summary: >-
  The first real follow: 94 seconds round the building, and what held it back
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# Finding 276: The first real follow: 94 seconds round the building, and what held it back

## What was found

2026-12-20, 12:32:56 to 12:34:57, daylight: one press on the radio, automatic take-off, 15 s of hover, **94 s of following the owner on foot round the building**, landing by the owner's switch. No stick touched. The drone flew 86 m and was 25 m from the follow's start at the farthest. To the owner it looked fine.

**Corrected the same afternoon.** The first version of this page said the drone flew too high in the second half. It had taken the program's own figures without testing them against the video. Measured in the video it did not: it was **too low in the first half, about right in the second, and too far back all the way**. Times are the Pi's (the named video's second = this less 46.8).

| | The program believed | By the video |
|---|---|---|
| Height, hover before the follow (48 to 63 s) | 3 to 4 m | 2.6 m over the owner's feet |
| Height, 73 to 104 s (goal 2.0) | about 2.0 | **1.7**; the lens below the top of the owner's head in 72% of the pictures, lowest 1.1 at 83 s |
| Height, 109 to 157 s | about 2.0 | 2.0 |
| Distance, 73 to 104 s (goal 2.5) | about 3.2 | **3.7** |
| Distance, 109 to 157 s | about 3.9 | **4.6** |
| In 1.8 to 3.2 m, 73 to 157 s | a third | **14%** |

Standing or nearly: 3.6 m away in the middle; slow walk 4.5; brisk walk 5.9. Over 5.5 m at 65 to 67, 80 to 82, 109 to 111 and 133 to 138 s, each time with the forward order at or near its limit of 2.5 m/s: it was catching up.

| Also | |
|---|---|
| Wearer held | 96.7% of the follow; three short losses (about 1.7, 0.5 and 1.3 s), each found again by itself |
| Shirt answers on the wearer | shirt 72%, not the shirt 25% (mostly from behind), unsure 3% |
| Wrong person | never followed; nobody else close by |
| Wearer walking at the drone (104 s) | it climbed, as built |
| Landing | 3.8 s from the switch to the ground, motors off 2 s later, upright |
| GPS | speed error 0.12 to 0.44 m/s, 9 to 17 satellites, no drop-out |
| Motors | 51 to 59% order on average, full order in 0.2% |

**Causes, measured:**

1. **The camera angle in the program is wrong by about 12 degrees** ([[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]]). It takes the lens to look 11.6 degrees under the Pixhawk's level; the level lines on the buildings say 0.7 above, and upright edges 0.4 above; an indoor video shows the same angle already on 2026-12-19 at 14:42, before the failed take-offs. So it believed itself higher than it was and the wearer nearer, by about half a metre.
2. **The detector on the camera's chip puts every box 35 to 70 pixels too high** ([[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]]). Seen in every picture and repeated on the PC. It hides part of the first error in the height.
3. **The height correction stops at 2 m** ([[projects/drone/problems/F25-the-height-correction-stops-at-2-m|F25]]), reached for good from about 104 s. Here it did good by accident: without the stop the wrong angle would have pulled the drone lower still.
4. The rest of the distance is trailing behind a walking wearer ([[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]]): even by its own figures it stood too far.

**How far to trust this.** The landing uses no camera and no angle: the barometer came down 1.61 m, so the lens was about 1.7 m up; the video gives 1.7 with the measured angle and 2.3 with the assumed one. The building lines agree in four stretches of the flight (+0.5 to +2.9, 193 pictures). The wearer is taken as 1.80 m tall, the lens as the maker's 66.3 degrees; the lawn is not level, so a few tenths of a metre stay open.

**It rocks:** the forward order changed between forward and back about 30 times a minute. Whether the wrong angle makes it, as the nose goes up and down, is not tested.

**The battery warnings** were the Pixhawk's running estimate in flight, not a check from before the start. Low at 43 s (15% left by its count), critical at 62 s (7%), in a moment of 24 A; emergency first at 62 s, steady from 80 s; the spoken "Emergency" came at 118 s. The voltages are real: 12.35 V before the start, 10.7 V under load at the end, 11.4 V just after. The percentage is too dark: it took 3.6 V a cell under load for empty and allowed nothing for the sag (its own resistance figure stood near 0), so it said 0% at 100 s and 36% a second after the motors stopped. Counted were 419 of 1,800 mAh; that sensor has never been checked. The voltage was set to the charger's cell readings on 2026-12-07 (12.506 V, read back as 12.51), not at the same moment and never under load. No check before arming is set to stop a weak battery (`COM_ARM_BAT_MIN` -1) and the warnings do nothing (`COM_LOW_BAT_ACT` 0). On 2026-12-19 no warning came in 49 s, at 28% left.

**After the landing** the Pixhawk named its mode "Offboard" again and the program engaged on the ground ([[projects/drone/problems/F26-after-an-automatic-landing-the-program-starts|F26]]). The motors were off and stayed off. The owner picking the drone up looks in the records like a crash; it was none.

## Record

All figures of both flights, the second-by-second timelines and how to review them: [[journal/drone-session-2026-12-20-first-follow-flights|the session page]].

`data/flight-review-2026-12-20/`: `log.py`, `follow.py`, `height.py` (the program's own figures), `battery.py`, `measure_video.py`, `video_check.py`, `horizon.py`, `verticals.py`, `turned_boxes.py`, `true_place.py`. Private: `sim/flights/real/field_2026-12-20_follow/` and the named videos of 2026-12-20_12-32-56; second copy made. The Pi's clock stood 15 h 14 min behind. Pi time = log time + 42.49 s (first taken as 42.63) = video time + 46.84 s (boxes agree within 1 to 3 pixels all through). Settings as `data/known-good-2026-12-19/`.

## Leads to

[[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]], [[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]], [[projects/drone/problems/F25-the-height-correction-stops-at-2-m|F25]], [[projects/drone/problems/F26-after-an-automatic-landing-the-program-starts|F26]]; [[projects/drone/problems/L20-real-back-views-of-the-wearer-are|L20]] (back views refused, here 25% and no follow lost for it); [[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]]. Nothing in the program or on the drone was changed.
