---
title: >-
  Finding 237: The straight-line follow and the Land switch work in the simulator
category: projects
tags: [drone, finding, audit]
node: finding
id: 237
number: 237
status: recorded
sources:
  - "conversation"
created: 2026-12-17T21:07:12Z
updated: 2026-12-17T21:51:03Z
summary: >-
  The straight-line follow and the Land switch work in the simulator
provenance:
  extracted: 0.8
  inferred: 0.15
  ambiguous: 0.05
base_confidence: 0.7
lifecycle: draft
lifecycle_changed: 2026-12-17
---

# Finding 237: The straight-line follow and the Land switch work in the simulator

## What was found

The owner's first real follow, flown in the simulator as it is to be flown (2026-12-17): the wearer stands about 6 m ahead facing the drone, one press takes off with detection on (the early radio file), the drone finds them, they walk 30 m in a straight line (0.8 to 1.4 m/s, up to 25 degrees off the nose, wind and GPS error as in join6, another person aside), the drone follows, and SC down lands it where it is.

- **line4: 12 of 12** with the box height's range taking over from the feet's row between 6 and 9 m (`range_far_height_from_m` 6, `range_far_height_to_m` 9; off by default: the walking set was worse with it, walk26 9, walk27 8 and walk28 9 of 12 against the defaults' 11 and 10). Seen on the ground before the press in all twelve, never over the head, never with the other person.
- **The Land switch:** 36 of 36 landings from the follow (line2 to line4) stopped upright, 6.5 to 7.9 s from the switch, median 0.25 to 0.40 m from where SC went down, 1.28 m at most (in wind, moving 0.66 m/s at the switch). The radio file's own recorded channels flew it 3 of 3 (S29).
- **Facing matters:** with their back to the drone the wearer was found in 4 of 12 (line2, L18); facing it, 12 of 12.
- **Far off the feet's row rocks the chase:** 12 m behind, the feet's-row range swung 0.5 m with a pitch of +-14 degrees while the box height's swung 0.11 m; the gap held at 12 m for 12 s (line3 line_03). With the box height from 6 m on, the same flight was too far 4.5 s.

Not shown here: the real Pi on the drone, the real camera, the real radio (H3, H12, H4).

## Record

- 11:57: **the straight-line follow (the owner's first real follow) and the Land switch.** The radio file now lands on SC down (Land over every mode, Follow off, no press counts, the arm channel untouched; SC up again: Hold, never a new climb): both radio files pass 28 of 28 cases on the radio's firmware code (`tools/one_button/radio/`). line1 was set up wrong (the walk began before the take-off; GPS zone 2 never let PX4 arm). line2: 4 of 12. In the four the drone took off with detection on, followed the full 30 m (90 to 97% of the time in range, nearest 1.59 to 1.78 m, never over the head) and landed on the Land switch. In the other eight the wearer stood with their back to the drone and the shirt check said "can't tell" throughout: no lock (logged as [[projects/drone/problems/L18-a-wearer-standing-with-their-back-to|L18]]). All twelve landed on the switch, motors stopped, upright. line3 flies them facing the drone until the walk begins, as on the flight card.
- 13:05: **line3: 11 of 12**, the wearer facing the drone until the walk began (flight card). All twelve saw them on the ground before the press (first seen 0.0 s), took off, followed the 30 m (70 to 95% of the time in range, nearest 1.50 to 2.09 m, never over the head, never with the other person) and landed on SC: motors stopped, upright, 7.2 to 7.9 s from the switch, median 0.28 m from where SC went down, 1.20 m at most (line_11, 0.43 m/s at the switch). line2's 12 landings: median 0.23 m, 0.56 m at most. The miss, line_03: the wearer walked off while the drone was still climbing, and 12 m behind the chase rocked: pitch +-14 degrees every 1.5 s, the feet's-row range swinging 0.5 m with it (correlation with the pitch -0.42) while the box height's range swung 0.11 m, so the wearer's estimated speed and the command swung 0 to 2.3 m/s and the gap held at 12 m for 12 s: too far 10.1 s, over the 10 s mark. Change, off by default: `range_far_height_from_m` / `range_far_height_to_m`, the box height's range taking over from the feet's row between them (`target_geometry.cpp`, build `shirt_node_first24`, 1,044 checks). `line4` (line3 with 6 to 9 m) and `walk26` (walk17 with it) are queued. walk24 (chase limited to 1.8 m/s): 9 of 12 against walk17's 11, though 5 losses against 12.
- 16:05: **line4 (the box height's range from 6 to 9 m): 12 of 12**, once the scorer was put right: after the Land switch PX4 shows Offboard again on the ground, so the time sitting landed 1.6 m from the wearer counted as too near (line_08, 5.4 s). The follow now ends where Land begins (`takeoff_case.py`); line3 re-scored so is still 11 of 12 (line_03, too far 10.1 s), and line4's line_03 was too far only 4.5 s. line4's landings: median 0.40 m from where SC went down, 1.28 m at most (0.66 m/s at the switch). `land.csv` from the radio file flew 3 of 3 in PX4 (S29). walk26 (walk17 with the setting): 9 of 12 against 11, but the setting was in use in none of the 10 s before any near pass, and walk_04 never had the wearer beyond 6 m (so flew as the defaults); walk27 flies the same set again before it is adopted.
- 16:51: **walk27 (walk26 again): 8 of 12, 25 losses.** The walking set is worse twice with the box height's range on (9 and 8 of 12 against walk17's 11), so it stays off by default; line4's 12 of 12 was flown with it on, line3's 11 of 12 is the default. One way it reaches the near follow: the wearer's width, which carries the range once the feet are cut, was learned from the blended range. Now learned from the feet's row only (build `shirt_node_first25`, same output with the setting off). walk29 (today's defaults on first25, the control: does walk17's 11 still hold?) and walk28 (the setting on, the width from the feet) are queued.
- 18:02: **walk29 (today's defaults, first25): 10 of 12, 14 losses; walk28 (the setting on, the width from the feet): 9 of 12, 17 losses.** Across the runs the defaults scored 11 and 10, the setting 9, 8 and 9, so it is not adopted and stays off; the run-to-run spread of the defaults is about one walk in twelve. walk29's misses: walk_05 (too near 7.0 s, the wearer walking back at the drone ahead to the right) and walk_06 (walking straight back at it from behind, too far 10.5 s, as in every set). walk28's: walk_04 (too near 4.5 s, 0.42 m over the head), walk_06, walk_09 (too far 14.8 s). The straight-line result to fly is line3's: 11 of 12 on the defaults, every landing upright.
- 2026-12-18, 05:41: **the straight-line follow with the Pi's program on the real Pi (`pi10`): the five that flew are all good.** Six of line3's twelve, chosen before the first flight, from the drone's own settings file with today's defaults, the PC playing the AI Camera (`tools/one_button/cases/pi10.json`; mark: line3's, 5 of 6 or better). In range 81 to 96% of the time, never nearer than 1.57 m, too far for 3.8 s at most, 1.69 m up at the lowest, landed on SC with the motors stopped, 6.1 to 7.7 s after the switch and 0.02 to 0.45 m from where it was thrown (0.23 m in the middle). The Pi looked at 13.8 pictures a second, the longest wait between two 0.12 s, 33 to 35 ms a shirt check, 41 to 43 C, never throttled. The sixth, line_01, never took off: PX4 did not get ready in the simulator, which had just been cut off from the set before. It is flown again. The link to the autopilot was the network, not the lead: the simulator is on the PC.
- 2026-12-18, 05:57: **`pi10` complete: 6 of 6.** line_01, flown for the first time (its first try had ended before take-off, and a second was skipped by the script because the failed start had left a log): in range 90% of the time, never nearer than 1.93 m, too far for 2.1 s at most, landed 6.3 s after the switch, 0.40 m off. Over the six: 0.02 to 0.45 m from where the switch was thrown, 0.31 m in the middle; the Pi at 43 C at most, never throttled. Flown on today's defaults, which still come down on a wearer who crouches and too near one whose legs are hidden ([[projects/drone/findings/finding-239-the-drone-came-down-on-a|finding 239]]): no real follow before that is settled.

## Leads to

[[projects/drone/problems/L18-a-wearer-standing-with-their-back-to|L18]], [[projects/drone/problems/S29-the-radios-take-off-logic-exists-only|S29]], [[projects/drone/problems/S28-the-one-button-take-off-has-only|S28]], [[projects/drone/problems/H12-the-take-off-settings-and-the-radios|H12]], [[projects/drone/findings/finding-229-the-approach-settings-of-walk15-hold|finding 229]] (the walking sets).
