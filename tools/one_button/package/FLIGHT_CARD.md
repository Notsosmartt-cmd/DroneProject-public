# Flight card: the one-button take-off

**NOT RELEASED. Not on the drone or the radio. Use it only when this line says released (wiki: S28, H12).**

## Before the first flight, propellers off

1. Save the Pixhawk's settings and a checked backup of the radio's card.
2. Load `pixhawk-takeoff.params`, restart, read every line back.
3. Drone standing level on a table: the Pixhawk's pitch must read about **-10 degrees** (nose down). If it reads +10, stop: the level setting has the wrong sign.
4. Radio: choose the model TAKEOFF. In QGroundControl's radio page:

| Do | Must show |
|---|---|
| Throttle at the bottom, SB down, SD up, press SE | channel 6 about 1244, then channel 7 up for 20 s, then channel 6 about 1413 |
| Move SB during the 20 s | channel 6 follows SB at once, channel 7 drops |
| Hold SE, then bring the throttle down | nothing |
| Hold SE while switching the radio on | nothing |
| SA | the motors stop (kill) |
| Radio off | the Pixhawk reports the loss and what it does |

## The flight

- Open sky, no trees above, flat ground. Stand in front of the drone, facing it: put it down, then walk **8 big steps** straight ahead of its nose and turn round. Anyone else stands behind you. Expect it up to **3 m from the start and 1 to 3 m high**.
- Battery full. GPS accepted: QGroundControl shows "Ready to fly". Phone filming from a fixed place.

1. Throttle at the **bottom**, SB **down** (Position), SD **up** (Follow off).
2. Press SE once. It arms, climbs and hovers in about 10 s. Nothing happens: wait for GPS, SB up and down again, press once more.
3. First flight: no Follow. Let it hover 20 s.
4. Down: SB to the middle and back down, throttle still at the bottom. It lands and stops the motors.

## If something is wrong

| What | Do |
|---|---|
| It drifts towards something | throttle to the **middle**, SB to the middle, fly or land by hand |
| It must come down now | SB to the middle and back, throttle at the bottom |
| It is about to hit a person | **SA: kill.** It falls (from 1.4 m it reached the ground at 5 m/s) |

A press while it flies does nothing. Moving SB always gives the modes back to the pilot.
