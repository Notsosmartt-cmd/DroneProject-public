# Bench tests before the first real follow

For the owner with an agent at the PC, about 45 minutes. **Propellers OFF for everything except the last step.** Stop at the first test that fails and write down what was seen. The field card is `FLIGHT_CARD.md` beside this file.

## What is already done (2026-12-19, by software, no hands needed)

- **Radio:** model TAKEOFF1 in slot 1, the one it starts with; all 31 cases pass on the radio's own firmware code; file on the card checked byte for byte. New: the press also counts with SD (Follow) down, and then it follows by itself after the take-off. The earlier TAKEOFF is in slot 6, POCKET in slot 5. **Do not fly POCKET:** with the Pixhawk's present settings its SC switch arms the drone.
- **Pixhawk:** all 1,207 settings read at 11:15, the same as loaded and checked on 2026-12-18. Nothing was written today. Radio lost: it lands. Pi lost: it hovers. Fence: 40 m round the take-off, 20 m high, it stops and hovers there.
- **Pi:** the new program built and tested there (1,481 checks), models in place, backed up before the change. Six minutes as on the drone: 14.0 looks a second, 44 degrees, both videos written.
- **Simulator:** today's flight 12 of 12, crouches and walls 8 of 8, with the real Pi in the loop 3 of 3.
- **Not done, because it needs hands:** everything below.

## For the agent: how to look

- Pi: `ssh -i ~/.ssh/drone_pi drone@192.168.50.2` from Git Bash. The drone's program starts by itself (`shirt-node` service): `systemctl is-active shirt-node`; its newest log: `ls -t ~/node_logs/service_*.txt | head -1`.
- **The Pi's program holds the line to the Pixhawk and the camera.** For tests 1 and 2, first `sudo systemctl stop shirt-node`, afterwards `sudo systemctl start shirt-node`.
- Do not change settings on the Pixhawk or the radio, and do not flash anything, without the owner's word. To go back: `data/bench-2026-12-19/pixhawk-1115.params`, and for the radio `B:/DroneRadio-Backups/2026-12-19_111205`.
- Never write a GPS position into a file or a message.

## 1. Radio: the switches (10 min, no battery; the Pi on its adapter, the Pixhawk on USB)

Owner: unplug the radio's USB cable. Its screen must say **TAKEOFF1**. Agent: stop `shirt-node`, then

    ~/venvs/mavproxy/bin/python ~/switch_test/switch_watch.py 600 ~/switch_test/one_press_$(date +%H%M).csv

It prints every change. Nothing arms: there is no GPS indoors, and the propellers are off all the same.

| # | Owner does | Must show |
|---|---|---|
| 1 | Throttle at the bottom, SA up, SB down, SC up, SD up | channel 6 about 2012, 7 about 988, 8 about 988 |
| 2 | Press SE | channel 6 about 1244 (Takeoff), 7 about 2012 (arm) for 20 s, then 6 about 1413 (Hold), 7 back to 988 |
| 3 | SD down | channel 8 about 2012 (Follow) |
| 4 | SD up | channel 8 back to 988 |
| 5 | SC down | channel 6 about 1756 (Land), 8 about 988 |
| 6 | SC up, SB up, SB down | channel 6 about 2012 again: ready for a new press |
| 7 | **SD down, wait 5 s** | channel 8 stays **988** (no Follow on the ground) |
| 8 | **Press SE, SD still down** | as row 2; half a second after channel 6 goes to 1413, channel 8 goes to 2012 **by itself** |
| 9 | SC down | channel 6 about 1756, 8 drops to 988 |
| 10 | SC up, SB up and down, throttle at half, press SE | nothing on 6 and 7 |
| 11 | SA down, then up | channel 5 jumps to about 2012 and back (kill) |
| 12 | Radio off for 5 s, then on | the Pixhawk says that manual control was lost, then that it is back |

## 2. The Pi on the drone's battery (15 min)

Never done yet, and the flight depends on it. The steps are in the wiki, `wiki/projects/drone/problems/H13-the-pi-has-not-run-on-flight.md`, "Fix": smoke stopper first, 5.0 to 5.4 V at lead A, then the Pi on it. The two rules that matter most: **never the USB-C adapter and lead A together**, and wire 1 goes to Pi pin 2, wire 5 to pin 9.
Pass: the Pi answers on 192.168.50.2 and `vcgencmd get_throttled` says `0x0` during and after two minutes with the program running.

## 3. It starts by itself and sees the shirt (10 min, on the battery, no adapter)

1. Battery in, hands off. Agent: the newest service log must say "announced: ready". Note the seconds from plugging in (the card says wait 2 minutes).
2. Owner in the blue shirt, 3 to 5 m in front of the camera, whole body in view, good light: first facing it, then the back, 10 s each. The log must say "announced: wearer seen".
3. Note whether a sound is heard: two equal notes when the Pi is ready, three rising ones when it sees the wearer. It is not known whether this drone's buzzer is fitted. If nothing is heard, the owner goes by the waiting times on the card.
4. Film a test without arming, then look at it together. The person must be sharp, upright and in a box:

       sudo systemctl stop shirt-node; cd ~/node_src; K=$(sed 's/#.*//' pi-follow.txt | tr -d ' \r' | grep '=')
       timeout -s INT 60 ./build/node/shirt_node node/config/bench.conf $K flight_video_always=true; sudo systemctl start shirt-node
       ls -t ~/flight_videos | head -1

   Copy the folder to the PC into `sim/flights/real/` (git-ignored: it may show the building) and open both files in VLC. If the picture is soft at 3 m, the lens has to be focused: `wiki/references/drone-camera-mount-as-built.md`.

## 4. Level and tilt (5 min)

Drone on a level table. The Pixhawk's pitch reads about **-10 degrees** (nose down). The camera must not have moved since 2026-12-12 (22 degrees down on the frame). Four degrees wrong brought the simulated drone to 0.2 m from the wearer. If it was knocked, measure it again: `docs/CAMERA_ANGLE_GUIDE.md`.

## 5. Outdoors, propellers still OFF: arm, kill, film (5 min, at the building or the field)

Open sky, battery in, wait 2 minutes for GPS. Hold nothing near the motors.

1. Ready position, SD up, press SE: the motors start. **SA down after 3 s:** they stop at once.
2. SA up, SB up and down, press SE again. After 3 s **SC down**, wait 10 s; if the motors still turn, SA down. (On the ground without propellers it cannot tell that it has landed.)
3. Wait 20 s. There must be two new folders in `~/flight_videos`, each with `clear.ts` and `detect.ts`.

## 6. Last: propellers on

Right propeller on each motor, tight, all four free to turn by hand, nothing loose, battery strapped, charged (about 12.4 V or more). Then the field card.

## Record

Results into `wiki/projects/drone/problems/H12-the-take-off-settings-and-the-radios.md` (History) and the build tracker, with times.
