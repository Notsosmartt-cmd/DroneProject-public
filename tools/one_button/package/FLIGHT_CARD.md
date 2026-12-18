# Flight card: the one-button take-off

**NOT RELEASED. The settings are on the Pixhawk since 2026-12-18, read back 27 of 27. The radio loads the model TAKEOFF (slot 1) since 2026-12-18; POCKET is in slot 5. Use it only when this line says released (wiki: S28, H12).**

**The model and the settings go together.** With these settings on the Pixhawk, the old model POCKET **arms the drone with SC** (its channel 7) and switches Follow on with SD at any time. To fly POCKET again, put the saved Pixhawk settings back first (`data/bench-2026-12-18/pixhawk-before-load-1354.params`).

## Before the first flight, propellers off

1. Done 2026-12-18: the Pixhawk's settings saved, the radio's card backed up and checked.
2. Done 2026-12-18: `pixhawk-takeoff.params` loaded, restarted, every line read back.
3. Done 2026-12-18, read -10.1; again if the board is moved. Drone standing level on a table: the Pixhawk's pitch must read about **-10 degrees** (nose down). If it reads +10, stop: the level setting has the wrong sign.
4. Radio: choose the model TAKEOFF and read that name on its screen. In QGroundControl's radio page:

| Do | Must show |
|---|---|
| Throttle at the bottom, SB down, SD up, press SE | channel 6 about 1244, then channel 7 up for 20 s, then channel 6 about 1413 |
| Move SB during the 20 s | channel 6 follows SB at once, channel 7 drops |
| Hold SE, then bring the throttle down | nothing |
| Hold SE while switching the radio on | nothing |
| SC down, at any point above | channel 6 about 1756 (Land), channel 8 (Follow) down, channel 7 as it was |
| SC up again | channel 6 about 1413 (Hold); moving SB gives SB's mode |
| SC down, then press SE | nothing |
| SA | the motors stop (kill) |
| Radio off | the Pixhawk reports the loss and what it does |

## The flight

- Open sky, no trees above, flat ground. Stand in front of the drone, facing it: put it down, then walk **8 big steps** straight ahead of its nose and turn round. Anyone else stands behind you. Expect it up to **3 m from the start and 1 to 3 m high**.
- Battery full. GPS accepted: QGroundControl shows "Ready to fly". Phone filming from a fixed place.

1. Throttle at the **bottom**, SB **down** (Position), SD **up** (Follow off).
2. Press SE once. It arms, climbs and hovers in about 10 s. Nothing happens: wait for GPS, SB up and down again, press once more.
3. First flight: no Follow. Let it hover 20 s. **No Follow at all until the wiki's F21 is closed:** in the simulator the drone comes down to 1.15 m when the wearer crouches, and comes over them when a low wall, a hedge or a car hides their legs.
4. Down: **SC down.** It lands where it is and stops the motors: in the simulator 6 to 8 s from 2 m, 0.3 m from where it was (1.2 m at most, in wind). Then SC up.

## If something is wrong

| What | Do |
|---|---|
| It drifts towards something | throttle to the **middle**, SB to the middle, fly or land by hand |
| It must come down now | **SC down**: it lands where it is, also while following |
| It is about to hit a person | **SA: kill.** It falls (from 1.4 m it reached the ground at 5 m/s) |

A press while it flies does nothing, and while SC is down. Moving SB always gives the modes back to the pilot; SC down takes them for the landing.
