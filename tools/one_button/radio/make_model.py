"""Write the Pocket's take-off model: a copy of the model in use with the take-off logic added (wiki problem S29).

    python -I tools/one_button/radio/make_model.py BACKUP/card/MODELS/model00.yml tools/one_button/radio/takeoff_model.yml

Reads a backed-up model, writes a new file, touches no radio. Only channels 6, 7 and 8, the logical switches and the name
change; sticks, kill (channel 5), protocol and receiver number stay. Tested on the firmware's own code: test_model.sh.

  SE  the button that springs back: GO       SB  Stabilized / Altitude / Position       SD  down: Follow       SA  kill
  SC  down: LAND where it is (2026-12-17, the owner: one switch that lands it in place, no flying home). Over everything but the kill:
      channel 6 Land (+50%, 1756 us: PX4's slot 5, COM_FLTMODE5 = 11), channel 8 Follow off, and no press counts. SC up again: the
      mode it would have had, except that a take-off climb never restarts (Hold). Channel 7 (arm) is left alone: let go in the climb
      PX4 could stop the motors.

  L1  throttle at the bottom                      L6  latched: set by L5, let go when SB leaves Position
  L2  the button has been seen released           L7  20 s since L6
  L3  L1 and SB on Position, Follow off           L8  L6 and not L7: the take-off phase   -> channel 6 Takeoff
  L4  L3 and L2, SC up: a press counts            L9  L8 for 0.2 s                        -> channel 7 up (arm)
  L5  the moment the button goes down, if L4      L10 20.5 s since L6;  L11 L6 and not L10 -> channel 8 held down

--early (2026-12-16, take-off and detection together): Follow put on during the take-off ends it and takes over, from 6 s after the press.
  L12  6 s since L6                               L15  L10 or L14: Follow may start
  L13  latched: L12 and Follow on, until L6 goes  L16  L7 or L13: the take-off phase is over
  L14  L13 for 0.5 s: Hold first, then Follow     channel 7 stays up until L7, 20 s: let go in the climb PX4 could stop the motors
  L17  L12 and Follow on

--one (2026-12-19, the owner: one press, then it looks for me and follows): the press counts with SD down (Follow) too. SD down before
the press: take-off, hover until 20 s after the press, then Follow by itself. SD up: it hovers, and SD is put down when wanted.
  L13 waiting for the press (L1, SB on Position, no L6): channel 8 held down, so that Follow is never asked for on the ground

Times are delays, never durations: in this firmware a duration runs on after its switch has gone, so moving SB would not have
given the modes back for up to 20 s, and a second press would have got what was left of the first one's 20 s.
"""
import re
import sys

early, one = "--early" in sys.argv, "--one" in sys.argv
assert not (early and one)
src, dst = [a for a in sys.argv[1:] if not a.startswith("--")][:2]
t = open(src, encoding="utf-8", newline="").read()
nl = "\r\n" if "\r\n" in t else "\n"
t = t.replace("\r\n", "\n")
t = re.sub(r"^checksum:.*\n", "", t)
assert "logicalSw:" not in t, "the model already has logical switches"


def mix(ch, source, weight=100, switch="NONE", how="ADD"):
    return (f" -\n   weight: {weight}\n   destCh: {ch}\n   srcRaw: {source}\n   carryTrim: 0\n   mixWarn: 0\n   mltpx: {how}\n   offset: 0\n"
            f'   swtch: "{switch}"\n   flightModes: 000000000\n   delayUp: 0\n   delayDown: 0\n   speedUp: 0\n   speedDown: 0\n   name: ""\n')


head, rest = t.split("mixData: \n", 1)
end = re.search(r"^\S", rest, re.M).start()
blocks = [" -\n" + b for b in rest[:end].split(" -\n") if b.strip()]
ch = lambda b: int(re.search(r"destCh: (\d+)", b)[1])  # noqa: E731
assert sorted(map(ch, blocks)) == list(range(len(blocks))), "expected one mix line a channel"
assert "srcRaw: SA\n" in blocks[4] and "srcRaw: SB\n" in blocks[5], "channels 5 and 6 are not SA and SB"

LS = [("VNEG", "Thr,-95", "NONE", 0), ("STICKY", "!SE2,NONE", "NONE", 0), ("AND", "L1,SB2", "!SD2", 0), ("AND", "L3,L2", "!SC2", 0),
      ("EDGE", "SE2,0,<", "L4", 0), ("STICKY", "L5,!SB2", "NONE", 0), ("AND", "L6,L6", "NONE", 200), ("AND", "L6,!L7", "NONE", 0),
      ("AND", "L8,L8", "NONE", 2), ("AND", "L6,L6", "NONE", 205), ("AND", "L6,!L10", "NONE", 0)]
if early:
    LS[7] = ("AND", "L6,!L16", "NONE", 0)                # the take-off phase
    LS[8] = ("AND", "L6,!L7", "NONE", 2)                 # the arm channel, the full 20 s
    LS[10] = ("AND", "L6,!L15", "NONE", 0)               # Follow held back
    LS += [("AND", "L6,L6", "NONE", 60), ("STICKY", "L17,!L6", "NONE", 0), ("AND", "L13,L13", "NONE", 5), ("OR", "L10,L14", "NONE", 0),
           ("OR", "L7,L13", "NONE", 0), ("AND", "L12,SD2", "NONE", 0)]
LS.append(("STICKY", "SC2,L5", "NONE", 0))          # Land asked since the press: the take-off phase is over for good
LS[7] = (LS[7][0], LS[7][1], f"!L{len(LS)}", 0)       # the take-off mode only while it was not
LS[8] = ("AND", "L6,!L7", "NONE", 2)                 # the arm channel its full 20 s whatever the mode (as --early)
LAND = "SC2"
if one:
    LS[2] = ("AND", "L1,SB2", "NONE", 0)
    LS.append(("AND", "L1,SB2", "!L6", 0))
new = blocks[:6]
new += [mix(5, "MAX", -17, "L6", "REPL"), mix(5, "MAX", -50, "L8", "REPL")]        # Hold 1415 us, then Takeoff 1244 us over it
new += [mix(5, "MAX", 50, LAND, "REPL")]                                          # Land 1756 us, last: over all of them
new += [mix(6, "MAX", -100), mix(6, "MAX", 100, "L9", "REPL")]
new += [mix(7, "SD"), mix(7, "MAX", -100, "L11", "REPL"), mix(7, "MAX", -100, LAND, "REPL")] + ([mix(7, "MAX", -100, f"L{len(LS)}", "REPL")] if one else [])   # and Follow off
new += blocks[8:]
ls = "logicalSw: \n" + "".join(f'   {i}:\n      func: FUNC_{f}\n      def: "{d}"\n      andsw: "{a}"\n      delay: {w}\n      duration: 0\n'
                               for i, (f, d, a, w) in enumerate(LS))
after = rest[end:]
k = after.index("flightModeData: ")                     # the firmware's own order: curves, points, logicalSw, ..., flightModeData
out = head + "mixData: \n" + "".join(new) + after[:k] + ls + after[k:]
out, n = re.subn(r'(header: \n(?:.*\n)*?   name: )"[^"]*"', r'\1"%s"' % ("TAKEOFF2" if early else "TAKEOFF1" if one else "TAKEOFF"), out, count=1)
assert n == 1
open(dst, "w", encoding="utf-8", newline="").write(out.replace("\n", nl))
print(f"{dst}: {len(new)} mix lines, {len(LS)} logical switches")
