# Field card: take-off, follow, land

**Ready for the bench tests (2026-12-19). Fly only after every test in BENCH_TESTS has passed.** In the simulator this whole flight passed 12 of 12, and 3 of 3 with the real Pi. Outdoors it has never flown yet.

## The switches

| Switch | Up | Down |
|---|---|---|
| **SE** (springs back) | | press once: **TAKE OFF** |
| **SD** | hover, do not follow | **FOLLOW me** |
| **SC** | normal | **LAND here, now** |
| **SA** | normal | **KILL: motors stop, it falls** |
| **SB** | | down = automatic (leave it there) |

**Three ways to stop it:**

1. **SD up:** it stops and hovers.
2. **SC down:** it lands where it is. Works at any time, also while it follows.
3. **SA down:** it falls. Only if it is about to hit somebody.

## Getting ready

1. Open flat ground, no trees or wires above, **nobody else in view**. Wear the blue shirt.
2. Radio on. Its screen must say **TAKEOFF1**.
3. Set: **throttle at the bottom, SA up, SB down, SC up**.
4. Drone on level ground, its nose pointing where you will stand. Battery in. **Do not move it.**
5. **Wait 2 minutes:** the Pi starts and the GPS finds its place.
6. Walk **8 big steps straight ahead of its nose**. Turn round and face it.

## Flight 1: up, hover, land (1 minute)

1. **SD up.**
2. Press **SE** once. It arms, climbs to about 1.5 m (1 to 3 m is normal) and hovers.
3. From 20 s after the press, watch it for 20 s more. It may drift a metre or so. It should not swing, spin or climb on.
4. **SC down.** It lands in 6 to 8 s and the motors stop.

Go on only if this flight was calm.

## Flight 2: the whole thing with one press

1. Reset: **SC up. SB up, then down again. Throttle at the bottom.**
2. **SD down** (Follow), before the press.
3. Stand 8 big steps ahead of the nose, facing it. Press **SE** once.
4. **Stand still.** It climbs and hovers for 20 s. Then it looks for you, turning slowly if it has to, and comes to about **4 m from you, 2 m up** (4 m since 2026-12-21: nearer, the level camera loses you under the picture). Give it 15 s.
5. **Straight walk:** turn your back to it and walk away slowly, about 20 steps. Stop. Stand still for 5 s. It may lean hard for a moment when it brakes: that is normal.
6. **Land: SC down**, with clear ground under the drone.

## Flight 3: with a turn

As flight 2, then after the straight walk and the 5 s stop:

- **Turn 45 degrees and walk on** 10 steps. Stop. If that was good, try a turn of **90 degrees at most**.
- **Never turn back towards it.** Turned right round, it came within 1 m of the walker in 1 flight of 3 in the simulator.
- **To swing it round where there is little room:** walk slowly round it in a circle, an eighth of the way. Stop until it has settled, then the next eighth. It turns about two thirds as far as you walk, so go by where its nose points. It drifts 3 to 5 m while doing this.

## Limits

- **Stay within 30 m of the take-off spot.** At 40 m it stops at its own fence and hovers.
- **Land after 3 minutes, 4 at the very most.** The battery is empty after about 6 to 7.
- Slow walk, no running. If somebody comes near: SD up, or land.

## If something is wrong

| What you see | Do |
|---|---|
| Nothing happens on SE | Throttle at the bottom? SC up? Wait a minute for GPS. SB up and down, press once more |
| It hovers and does not come to you | Face it. SD up, wait 2 s, SD down: it looks for you again |
| It stops following and hovers | The same: SD up, 2 s, SD down |
| It drifts towards something | **SC down** |
| It comes too close | Step aside, **SD up** |
| You want to fly by hand | **SD up first**, throttle to the **middle**, then SB to the middle |
| The radio goes off | It is set to land by itself |
| It climbs away or swings hard | **SC down**. If it does not obey: SA, when nobody is under it |

## After every flight

1. Motors stopped: **SA down** before you walk up to it.
2. **Wait 20 seconds, then unplug the battery.** The Pi is still saving the two videos.
3. Next flight: battery in, SA up, SB up and down, wait 2 minutes.

The Pi films every flight by itself, from the motors' start to 5 s after they stop: `clear.ts` (the plain picture) and `detect.ts` (with the boxes; the thick green one is who it follows). There is room for at least 60 flights.
