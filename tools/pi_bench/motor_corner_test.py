"""PROPELLERS OFF. Turns one motor at a time, slowly, in the order of the Pixhawk's numbers, so that somebody sees which corner answers (wiki H17).

On the Pi, over its lead to TELEM2 (shirt-node stopped):  ~/venvs/mavproxy/bin/python motor_corner_test.py PROPS-ARE-OFF [SPEED 0.12] [ROUNDS 2]
Number 1 should be front right, 2 rear left, 3 front left, 4 rear right. Refuses when armed. The radio's kill (SA) must be off or nothing turns;
pressing it stops everything. Writes no setting.
"""
import sys
import time

from pymavlink import mavutil

PLACE = {1: "front right", 2: "rear left", 3: "front left", 4: "rear right"}


def main(speed, rounds):
    m = mavutil.mavlink_connection("/dev/serial0", baud=921600, source_system=255, source_component=190)
    while True:
        h = m.wait_heartbeat(timeout=15) or sys.exit("no heartbeat")
        if h.autopilot == 12:
            break
    if h.base_mode & 128:
        sys.exit("armed: nothing done")
    for r in range(rounds):
        for n in (1, 2, 3, 4):
            print(f"{time.strftime('%H:%M:%S')} round {r + 1}: number {n}, should be {PLACE[n]}", flush=True)
            m.mav.command_long_send(1, 1, mavutil.mavlink.MAV_CMD_ACTUATOR_TEST, 0, speed, 2.5, 0, 0, n, 0, 0)     # value, seconds, -, -, motor n
            a = m.recv_match(type="COMMAND_ACK", condition="COMMAND_ACK.command==310", blocking=True, timeout=2)
            print("    the Pixhawk says", {0: "yes", 1: "not now", 2: "refused", 3: "cannot", 4: "failed"}.get(a.result, a.result) if a else "nothing", flush=True)
            if not a or a.result != 0:
                return
            time.sleep(5)
        time.sleep(4)


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] != "PROPS-ARE-OFF":
        sys.exit(__doc__)
    main(min(0.25, float(sys.argv[2])) if len(sys.argv) > 2 else 0.12, int(sys.argv[3]) if len(sys.argv) > 3 else 2)
