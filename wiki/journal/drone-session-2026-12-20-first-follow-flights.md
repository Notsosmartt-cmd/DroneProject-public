---
title: Drone session of 2026-12-20, the first two real follows and how to review them
category: journal
tags: [drone, flight, session, metrics]
sources:
  - "conversation"
  - "local: data/flight-review-2026-12-20/"
created: 2026-12-20T19:20:00Z
updated: 2026-12-20T19:20:00Z
summary: >-
  The way in for reviewing flights 40 and 41: the figures of both side by side, where every record and script is, what was first read wrongly, what is open, and where the drone's state of that day is archived
provenance:
  extracted: 0.9
  inferred: 0.1
  ambiguous: 0.0
base_confidence: 0.85
lifecycle: draft
lifecycle_changed: 2026-12-20
---

# Drone session of 2026-12-20, the first two real follows and how to review them

**Third flight, 15:44, the first with the lens-angle fix:** [[projects/drone/findings/finding-283-the-first-real-follow-with-the|finding 283]]; figures in `metrics_flight42.json` and `timeline_flight42.md`.

**What happened:** the drone took off, found the wearer, followed and landed by itself for the first time (flight 40, 12:32, [[projects/drone/findings/finding-276-the-first-real-follow-94-seconds|finding 276]]). In the second (flight 41, 13:21, [[projects/drone/findings/finding-280-the-second-real-follow-a-feeder|finding 280]]) it lost the wearer beside a feeder pole. Nothing was hit.

## The figures side by side

Middle (10% to 90%). "True" is measured on the clean video; the rest is the drone's own record.

| | Flight 40 | Flight 41 | Flight 42, with the fix |
|---|---|---|---|
| Follow: seconds / metres flown | 94 / 86 | 33 / 29 | 19 / 17 |
| Ended by | the pilot's land switch | the program: wearer not seen for 6 s | the pilot's land switch |
| Wearer held | 97% | 81% | 93% |
| Height over the feet, true, m (asked 2.0) | 1.8 (1.4 to 2.3) | 1.6 (1.5 to 1.8) | 2.5 (2.2 to 3.3) |
| the same, believed | 2.0 (1.9 to 2.3) | 2.3 (2.1 to 3.5) | 2.3 |
| Lens under the top of the head | 43% | 88% | 0% |
| Distance, true, m (asked 2.5) | 4.4 (3.0 to 6.7) | 4.1 (3.2 to 5.2) | 5.8 (4.1 to 7.9), whole body only |
| the same, believed | 3.6 (2.4 to 6.1) | 4.1 (2.4 to 5.2) | 4.2 |
| True distance in 1.8 to 3.2 m | 14% | 10% | 0%, whole body only |
| Wearer cut by the bottom edge | 28% | 33% | 32% |
| Answers on the wearer | shirt 72%, not the shirt 25%, unsure 3% | shirt 76%, not the shirt 22%, unsure 2% | shirt 69%, not the shirt 22%, unsure 10% |
| Pictures a second / to the answer, ms | 14.1 / 60 | 14.1 / 61 | 14.1 / 51 |
| Speed, m/s; most | 0.8 (0.1 to 1.9); 2.5 | 0.8 (0.1 to 1.9); 2.5 | 1.0 (0.1 to 1.8); 2.1 |
| Lean, degrees; most | 4 (2 to 12); 25 | 5 (1 to 12); 22 | 6 (1 to 11); 18 |
| Forward and back changes a minute | 27 | 29 | 28 |
| Motor orders, middle of each (front right, rear left, front left, rear right) | 0.51, 0.55, 0.53, 0.59 | 0.49, 0.53, 0.53, 0.57 | 0.50, 0.51, 0.52, 0.56 |
| Battery: rest before / after, V; amps; counted mAh | 12.35 / 11.42; 13.2; 419 | 12.33 / 11.51; 12.9; 386 | 12.45 / 11.98; 13; 150; no warning |
| GPS: speed error, m/s; satellites | 0.26 (0.18 to 0.36); 12 | 0.21 (0.15 to 0.28); 26 | 0.22; 23 |
| Vibration figure / clipped samples | 0.63 / 0 | 0.50 / 0 | 0.50 / 0 |

True distance exists only where the whole body is in the picture, so the nearest moments are missing from it. The findings give the same figures with a lens angle of +0.7; here it is +1.0, the middle of both flights: 0.05 m of difference.

## To review it yourself

| What | Where |
|---|---|
| Every figure, for a program to read | `data/flight-review-2026-12-20/metrics_flight40.json`, `metrics_flight41.json` (with modes, events, messages, every loss) |
| Second by second, true beside believed | `timeline_flight40.md`, `timeline_flight41.md` in the same folder; the second is the video's |
| How they are made | `metrics.py` there (after `clock.py`); for a new follow add its line to `FL` |
| Videos | `sim/flights/real/videos/2026-12-20_*`, private: `detect` with boxes, `clear` without |
| Raw records | `sim/flights/real/field_2026-12-20_follow/`, `field_2026-12-20_pole/`; second copy `B:\DroneProject-PrivateFiles\` |
| One question, one script | `horizon.py`, `verticals.py` (lens angle), `turned_boxes.py` (box shift), `corrected.py`, `corrected_41.py` (the corrections tried), `pole_place.py`, `battery_all.py`, `lens_in_fast_sim.sh`, `lens_why.sh` |

**Clocks:** Pi = video + 46.84 = log + 42.49 s (flight 40); video + 80.15 = log + 74.08 s (flight 41). Never from the mode change: it reaches the Pi up to a second late.

## Read wrongly at first

- "Too high and too far in the second half": the program's own height and distance, believed without looking at the video. It was too low.
- "The motors came back on after the landing": the owner picking the drone up.
- "A larger limit for the height correction is the fix" ([[projects/drone/problems/F25-the-height-correction-stops-at-2-m|F25]]): with the wrong lens angle it would have flown lower still.
- A third confirmation of the lens angle by the ground speed: it had used the first one's height, and was withdrawn ([[projects/drone/findings/finding-277-without-gps-on-the-real-follows|finding 277]]).

## Open, in order

1. [[projects/drone/problems/F27-the-program-takes-the-camera-to-look|F27]] lens angle and [[projects/drone/problems/D20-the-turned-detector-on-the-chip-puts|D20]] box shift, one change. [[projects/drone/problems/F28-the-drone-gives-up-looking-after-6|F28]] the search settings. 2. The distance of a half-hidden wearer ([[projects/drone/problems/F24-seen-at-an-angle-behind-a-wall|F24]], in work in another session). 3. [[projects/drone/problems/H19-the-battery-warnings-come-far-too-early|H19]] battery warnings, [[projects/drone/problems/F26-after-an-automatic-landing-the-program-starts|F26]] engaging on the ground, [[projects/drone/problems/F25-the-height-correction-stops-at-2-m|F25]]. 4. Trailing and rocking ([[projects/drone/problems/F23-at-a-brisk-walk-the-drone-stays|F23]]; the rocking has no page and no cause yet). No obstacle detection exists.

## The state that flew

`B:\DroneProject-Milestones\2026-12-20_first-autonomous-follow\`: Pixhawk, Pi, radio, records, with restore steps in its README (1,187 files, checksums checked). In the project: `data/known-good-2026-12-20/`; `python tools/pi_bench/known_good.py` says whether the drone is still like that (READY on 2026-12-20, about 14:15). The radio was not connected: its file is the one written on 2026-12-19, 16:35.
