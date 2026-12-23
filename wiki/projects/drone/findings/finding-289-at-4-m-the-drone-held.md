---
title: >-
  Finding 289: At 4 m the drone held the wearer 76 and 68 percent of the follow; the losses came from a second person, a low sun and walking back
category: projects
tags: [drone, finding, audit]
node: finding
id: 289
number: 289
status: recorded
sources:
  - "conversation"
created: 2026-12-21T23:46:37Z
updated: 2026-12-21T23:46:37Z
summary: >-
  At 4 m the drone held the wearer 76 and 68 percent of the follow; the losses came from a second person, a low sun and walking back
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-21
---

# Finding 289: At 4 m the drone held the wearer 76 and 68 percent of the follow; the losses came from a second person, a low sun and walking back

## What was found

Two follows on 2026-12-21 with the follow moved to 4 m ([[projects/drone/findings/finding-288-in-gazebo-with-the-real-camera|finding 288]], save state 5 `follow-4m-2026-12-21`), at about 15:25 and 15:29, low winter sun. PX4 logs 44 and 45, the Pi's records of every start, both videos (private: `sim/flights/real/field_2026-12-21_far/`, listed in `data/private_files.json`, second copy on B:). Clocks fitted on the nose angle: Pi time = log time + 24.18 (44) and -3.69 (45); video start at Pi time 28.97 and 12.80. "True" = measured on the clean video on the PC, as in finding 286.

| Flight | Follow s | Held | Losses a minute | Searches | Longest lost s | True distance, middle (10-90%) | Height over the feet, middle | 2+ people in view |
|---|---|---|---|---|---|---|---|---|
| 40 (before the fix) | 94 | 97% | 3.2 | 2 | 1.0 | 4.44 (3.04-6.68) | 1.84 | 1% |
| 43 (fix, 2.5 m) | 81 | 46% | 8.1 | 6 | 28.4 | 4.80 (3.52-7.98) | 2.40 | 18% |
| **44 (4 m)** | 122 | **76%** | 12.3 | 8 | 14.4 | 5.32 (3.99-12.83) | 2.22 | **34%** |
| **45 (4 m)** | 83 | **68%** | 8.0 | 5 | 12.8 | 6.48 (4.43-9.13) | 2.24 | **28%** |

- **The 4 m follow did what it was for.** Under 3 m the chip saw nobody in 27% and 25% of pictures, against 80% and 58% in flight 43. The "coming at the drone" climbs fell to 2 and 4. Nearest true distance 2.64 m and 3.71 m, no touch.
- **The losses had other causes** (`data/flight-review-2026-12-20/losses_44_45.py`). Of 36 losses, 18 were someone else in view not taken for the wearer and 18 a sighting too brief or too old, most under a second.
  - **A second person** walked near the wearer in both flights ([[projects/drone/problems/L21-with-a-second-person-close-by-the|L21]]). Others were in view in 28-34% of pictures, against 1% in flight 40. The drone never locked onto them; it dropped the wearer for moments while telling the two apart.
  - **Into the sun** (flight 45 at 29 s Pi time) the wearer was a dark outline. The shirt check scored them 0.0, and the drone lost them for 12.8 s and turned 345 degrees to find them ([[projects/drone/problems/L23-facing-into-a-low-sun-the-wearer|L23]]).
  - **Walking back towards the drone** at the end of each flight (149.7 s and 90.5 s) made it climb, lose the wearer and search until the landing. That is the field card's rule, not a new fault.
- **When the chip saw nobody, the wearer was really out of view.** The PC's detector found nobody in 78% and 88% of those pictures. The long exits from the picture all came after the search turn had begun (`review_44_45.py`).
- **It trails** ([[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]]). The true distance was 5.3 and 6.5 m against 4.0 asked; the program believed 5.1 and 5.7. The forward command was at its 2.5 m/s cap in about the top tenth, while the wearer's own speed reached 2.0-2.3 m/s.
- **The Pi** never throttled: 39 C at most, no under-voltage, no dropped camera pictures. CPU sat at 87-89%. The picture rate was 14.1 a second with one person, 11.2-11.9 with two and 10.4-10.8 with three, because the shirt check costs about 40 ms a person ([[projects/drone/problems/L22-the-shirt-check-costs-about-40-ms|L22]]).
- **The battery.** Flight 44 started at 12.31 V and used 537 mAh, with no warnings. Flight 45 started at 11.50 V (about half charge, likely the same pack), and its Low, Critical and Emergency warnings at 46, 72 and 78 s were real: 3.37 V a cell under load at 72 s. Together the two flights ran 4.4 minutes, over the card's 4 at most.
- **After each landing** the program engaged again on the ground (Pi 176.4 s and 108.0 s), the known [[projects/drone/problems/F26-after-an-automatic-landing-the-program-starts|F26]]; its fix is in Gazebo and not on the drone.
- **The Pi started five times** that day: a 32 s start on the ground before flight 44, the two flights, a 76 s start with no flight, and the bench. Two starts got the same clock and file names (no clock on the Pi); flight 44's records are whole.
- "Disarming denied: not landed" about 19.8 s after take-off is in every flight since 40: the radio's arm channel dropping back after the press, refused in the air. Not a fault.

## Record

Logs, videos and Pi records in `sim/flights/real/field_2026-12-21_far/`. Named videos `sim/flights/real/videos/2026-12-21_15-25-24_fifth-follow-*` and `..._15-29-16_sixth-follow-*`. Scripts in `data/flight-review-2026-12-20/`: `overview_44_45.py`, `clock.py`, `measure_video.py`, `review_44_45.py`, `losses_44_45.py`, `identity_all.py`, `compare_follows.py`, `view_by_distance.py` (flights 44 and 45 added).

## Leads to

[[projects/drone/problems/L21-with-a-second-person-close-by-the|L21]], [[projects/drone/problems/L22-the-shirt-check-costs-about-40-ms|L22]], [[projects/drone/problems/L23-facing-into-a-low-sun-the-wearer|L23]] (found, R044), [[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]], [[projects/drone/problems/F26-after-an-automatic-landing-the-program-starts|F26]]. Before: [[projects/drone/findings/finding-286-after-the-angle-fix-the-drone|finding 286]], [[projects/drone/findings/finding-288-in-gazebo-with-the-real-camera|finding 288]], [[projects/drone/findings/finding-287-with-the-real-lens-a-follow|finding 287]].
