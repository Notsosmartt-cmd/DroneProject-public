"""Record what the Pixhawk receives from the radio, for the switch test with the propellers off (wiki H12, the flight card's table). Reads only:
the one thing sent is the request for the radio channels at 20 a second.

On the Pi, over its lead to TELEM2 (port free):  ~/venvs/mavproxy/bin/python switch_watch.py SECONDS OUT.csv
Prints a line at each change of channels 5 to 8, of the flight mode, of armed, and of the sticks by a lot; everything goes into OUT.csv."""
import csv
import sys
import time

MAIN = {1: "Manual", 2: "Altitude", 3: "Position", 4: "Auto", 5: "Acro", 6: "Offboard", 7: "Stabilized"}
SUB = {1: "ready", 2: "Takeoff", 3: "Hold", 4: "Mission", 5: "Return", 6: "Land"}


def mode(custom):
    main, sub = (custom >> 16) & 0xFF, (custom >> 24) & 0xFF
    return SUB.get(sub, f"auto {sub}") if main == 4 else MAIN.get(main, f"mode {main}")


def moved(a, b):
    """the channels that changed by more than the noise: switches by 60, sticks by 250"""
    return [i + 1 for i in range(8) if abs(a[i] - b[i]) > (60 if i >= 4 else 250)]


def main(seconds, out):
    from pymavlink import mavutil
    m = mavutil.mavlink_connection("/dev/serial0", baud=921600, source_system=255, source_component=190)
    hb = m.wait_heartbeat(timeout=15) or sys.exit("no heartbeat")
    m.mav.command_long_send(1, 1, mavutil.mavlink.MAV_CMD_SET_MESSAGE_INTERVAL, 0, mavutil.mavlink.MAVLINK_MSG_ID_RC_CHANNELS, 50000, 0, 0, 0, 0, 0)
    t0, ch, state, n, last = time.time(), None, None, 0, None
    lo, hi = [9999] * 8, [0] * 8
    with open(out, "x", newline="") as f:
        w = csv.writer(f)
        w.writerow(["t_s", *[f"ch{i}" for i in range(1, 9)], "rssi", "mode", "armed", "text"])
        while time.time() - t0 < seconds:
            x = m.recv_match(type=["RC_CHANNELS", "HEARTBEAT", "STATUSTEXT"], blocking=True, timeout=1)
            t = time.time() - t0
            if x is None:
                continue
            kind = x.get_type()
            if kind == "STATUSTEXT":
                print(f"{t:7.2f}  says: {x.text}", flush=True)
                w.writerow([f"{t:.2f}", *[""] * 9, *(state or ("", "")), x.text])
            elif kind == "HEARTBEAT" and x.autopilot == mavutil.mavlink.MAV_AUTOPILOT_PX4:
                now = (mode(x.custom_mode), bool(x.base_mode & 128))
                if now != state:
                    print(f"{t:7.2f}  mode {now[0]}, {'ARMED' if now[1] else 'disarmed'}", flush=True)
                    state = now
            elif kind == "RC_CHANNELS":
                c = [getattr(x, f"chan{i}_raw") for i in range(1, 9)]
                n, last = n + 1, t
                lo, hi = [min(p) for p in zip(lo, c)], [max(p) for p in zip(hi, c)]
                w.writerow([f"{t:.2f}", *c, x.rssi, *(state or ("", "")), ""])
                if ch is None or moved(ch, c):
                    print(f"{t:7.2f}  channels {c}" + (f"  changed: {moved(ch, c)}" if ch else "  at the start"), flush=True)
                    ch = c
    print(f"{n} channel messages in {seconds:.0f} s, the last at {last and round(last, 1)} s; lowest {lo}, highest {hi}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(float(sys.argv[1]), sys.argv[2])
