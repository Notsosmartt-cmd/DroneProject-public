---
title: Drone session of 2026-12-19, bench tests to the first automatic flight
category: journal
tags: [drone, bench, flight, session]
sources:
  - "conversation"
  - "local: data/flight-review-2026-12-19/"
  - "local: data/bench-2026-12-19/"
created: 2026-12-19T23:20:00Z
updated: 2026-12-19T23:20:00Z
summary: >-
  What went wrong on 2026-12-19, what caused it, what was changed and what was guessed wrongly, from the bench tests to the first automatic take-off, hover and landing; each line links its page
provenance:
  extracted: 0.85
  inferred: 0.15
  ambiguous: 0.0
base_confidence: 0.85
lifecycle: draft
lifecycle_changed: 2026-12-19
---

# Drone session of 2026-12-19, bench tests to the first automatic flight

**Where it ended:** 18:04, the drone took off, hovered 40 s and landed by itself ([[projects/drone/findings/finding-272-the-first-automatic-take-off-hover|finding 272]]). Follow was off: it has not flown yet. This page is the way in; the detail is on the linked pages.

## The problems, in order

| Time | What was seen | Cause | What was done | Page |
|---|---|---|---|---|
| 13:20 | SC seemed reversed | the owner's "up" is the firmware's and the card's "down" | directions written down; a card in the owner's words | [[references/drone-radio-switch-directions|switch directions]], [[projects/drone/problems/P10-the-field-cards-up-and-down-are|P10]] |
| 14:28 | the Pi had never run on the drone's battery | | passed two minutes of full load; the second power module's voltage not metered (the owner's decision) | [[projects/drone/problems/H13-the-pi-has-not-run-on-flight|H13]] |
| 16:02 | SE did nothing | GPS position dropped for about 10 s around the press | seven GPS limits on the ground softened | [[projects/drone/problems/H16-the-press-met-a-moment-without-gps|H16]] |
| 16:21 | armed, leaned left, spun | **both left propellers slipping on their motors** (known only later) | | [[projects/drone/problems/H17-the-first-automatic-take-off-tipped-onto|H17]] |
| 16:23 | SE did nothing | kill switch on, throttle 4% up against the radio's 2.5% | radio: press counts up to 20% throttle; two power-on checks dropped | [[projects/drone/problems/H17-the-first-automatic-take-off-tipped-onto|H17]] |
| 16:52 | leaned left and spun, on a hard floor | the same | | [[projects/drone/problems/H17-the-first-automatic-take-off-tipped-onto|H17]] |
| 17:20 | the owner found the rear left propeller turning without its motor | nut not clamping | nut tightened: that motor went from 0 to about 8 A | [[projects/drone/problems/H18-the-rear-left-propeller-slipped-on-its|H18]] |
| 17:42 | leaned left, no lift, no spin | front left propeller slipping under power, though it gripped by hand | seated again and tightened: from 1 to about 21 A | [[projects/drone/problems/H18-the-rear-left-propeller-slipped-on-its|H18]] |
| 18:03 | motors idled, no take-off | throttle 18% up at the press, then let down: PX4 took it for the pilot. The looser radio rule let that press in | stick limit raised to 3.0 (it was 2.0 at the time) | [[projects/drone/problems/H15-a-bump-of-the-throttle-while-reaching|H15]] |
| 18:04 | **flew** | | | [[projects/drone/findings/finding-272-the-first-automatic-take-off-hover|finding 272]] |

## Guessed wrongly on the way

For whoever looks into a like fault: the drone leaned and spun for three hours while these were followed.

| Guess | Why it seemed right | What ruled it out |
|---|---|---|
| the stone slab and the grass | in the first video | the same on a hard floor |
| the two left propellers swapped | the left side did not lift | a photo from above; the owner's look |
| front left and rear right outputs changed over | the simulator leaned the same way | the plugs had not been moved since flights that lifted; then the battery current |
| front left motor or speed controller broken in the crash of flight 34 | it did not lift | the hum in the motion sensor: it turned fast |
| camera tilt, the Pixhawk's half turn, the Pi's power, GPS | the owner's questions | logs and video; on [[projects/drone/problems/H17-the-first-automatic-take-off-tipped-onto|H17]] |

**What would have found it at once:** holding each motor's bell and turning its propeller, hard. Then `data/flight-review-2026-12-19/amps_each.py` on the log (a motor at full order that draws nothing), and `rear_left.py` (one motor at full order in flight after flight since 2026-12-11). The simulator could not show it: it stands too wide to tip ([[projects/drone/problems/S37-the-simulated-drone-stands-on-a-20|S37]]).

## What is different on the drone and the radio now

| Where | Now | To go back |
|---|---|---|
| Pixhawk, GPS on the ground | `data/bench-2026-12-19/gps-soft.params` | `pixhawk-before-gps-144054.params`, same folder |
| Pixhawk, stick limit `MAN_OVERRIDE_SPD` | 3.0 since 18:20, not flown yet ([[projects/drone/problems/H15-a-bump-of-the-throttle-while-reaching|H15]]) | 2.0: `pixhawk-before-stick3-180913.params`; 1.0: `pixhawk-before-stick-162305.params` |
| Radio, slot 1 (TAKEOFF1) | `data/bench-2026-12-19/takeoff_model_one_loose.yml` | `B:/DroneRadio-Backups/2026-12-19_163325` |

`tools/one_button/` still holds the versions before these changes.

## The state it flew in, kept

- `data/known-good-2026-12-19/`: the Pixhawk's 1,207 settings, checksums of the Pi's program and models, the radio's model. It differs from the flight in one setting: the stick limit, 3.0 now, 2.0 then.
- **`python tools/pi_bench/known_good.py`**, the Pi on its cable: says READY, or what differs. It cannot see the propellers.
- The Pixhawk keeps no mission, fence or rally point, so a new place changes nothing there; its 40 m fence is drawn round the place where it is switched on.

## Videos

Six recordings, two views each. `data/flight_videos.csv` is the list: true start time, what it shows, the Pi's folder, the flight log, length, checksum. `sim/flights/real/videos/` has them under those names (`python tools/name_flight_videos.py` makes them; not in git). The originals are there too and on `B:\DroneProject-PrivateFiles`, and were then cleared from the Pi. The Pi's own folder names are 7 to 27 minutes early: it has no clock of its own. They take about 24 MB a minute, so 14 GB free is many hours.

## Tools made

- `tools/pi_bench/live_view.sh`: the drone's camera live on the PC.
- `tools/pi_bench/motor_corner_test.py`: one motor at a time, propellers off. Never run yet.
- `data/flight-review-2026-12-19/`: the scripts that read the logs; each says at its top what it answers.
- `docs/field-card-2026-12-19.png`, `docs/propeller-directions.png`.

## Still open

- The follow, flight 2: never flown on the real drone. Daylight, nobody else in view.
- A propeller can grip by hand and slip under power: grip check before and after every flight.
- [[projects/drone/problems/H15-a-bump-of-the-throttle-while-reaching|H15]] (stick bumps), [[projects/drone/problems/P10-the-field-cards-up-and-down-are|P10]] (the package's card), [[projects/drone/problems/S37-the-simulated-drone-stands-on-a-20|S37]] (the simulator's stance).
- The tipping H10 describes on 2026-12-11 and 12 fits the same slipping rear left propeller ([[projects/drone/problems/H10-first-manual-flight-tipped-and-did-not|H10]]); not proven.
