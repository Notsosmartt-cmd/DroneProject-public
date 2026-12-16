"""The battery of the simulated QAV250 (wiki problem S7): the pack sags with the current and the motors' full speed follows.

In WSL, beside a running simulator started with run_sim.sh --variant qav250_logs:
    python3 -I tools/flight_model/voltage.py --start 12.4 [--csv FILE] [--variant qav250_logs]
Reads the motor speeds PX4 sends to Gazebo (/qav250_0/command/motor_speed), works out command, current and volts with the
laws fitted by fit.py, and sets SIM_GZ_EC_MAX1-4 twice a second with px4-param. PX4's Gazebo bridge takes a changed setting
in flight, and the flight log keeps every value. --start: the pack's volts with nothing drawing current.
    python3 -I tools/flight_model/voltage.py --full-speed 11.0          prints the full speed in rad/s for that voltage
"""
import argparse
import json
import math
import os
import subprocess
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
CAPACITY_AH, DROP_PER_AH = 1.8, 0.75      # no-load volts lost per Ah drawn, a straight line over the middle of a 3S pack (estimate)


class Pack:
    def __init__(self, variant="qav250_logs"):
        name = variant.split("_turn")[0]
        r = json.loads((REPO / "sim/gazebo/variants" / name / "RECORD.json").read_text())
        self.law, self.mass, self.kt = r["law"], r["model"]["mass_kg"], r["model"]["motorConstant"]

    def full_speed(self, volts):
        return math.sqrt(self.mass * self.law["free_k"] * volts ** self.law["free_p"] / (4 * self.kt))

    def amps(self, u, volts):
        return self.law["I0_a"] + self.law["c_a_v3"] * (u * volts) ** 3

    def volts(self, u, no_load):
        v = no_load
        for _ in range(30):                # volts and amps depend on each other
            v = 0.5 * v + 0.5 * (no_load - self.law["R_ohm"] * self.amps(u, v))
        return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", default="qav250_logs")
    ap.add_argument("--full-speed", type=float)
    ap.add_argument("--start", type=float, default=12.4)
    ap.add_argument("--csv", default="")
    ap.add_argument("--secs", type=float, default=1e9)
    a = ap.parse_args()
    pack = Pack(a.variant)
    if a.full_speed:
        print(round(pack.full_speed(a.full_speed)))
        return
    from gz.msgs10.actuators_pb2 import Actuators
    from gz.transport13 import Node
    last = {"w": 0.0}
    node = Node()
    node.subscribe(Actuators, "/qav250_0/command/motor_speed",
                   lambda m: last.update(w=math.sqrt(sum(v * v for v in m.velocity) / max(1, len(m.velocity)))))
    px = os.path.expanduser("~/PX4-Autopilot/build/px4_sitl_default/bin/px4-param") if "PX4_PARAM_BIN" not in os.environ else os.environ["PX4_PARAM_BIN"]
    used, volts, full, t0, then = 0.0, a.start, pack.full_speed(a.start), time.time(), time.time()
    out = open(a.csv, "w") if a.csv else None
    if out:
        out.write("t_s,command,amps,volts,full_speed\n")
    while time.time() - t0 < a.secs:
        time.sleep(0.5)
        now = time.time()
        u = min(1.0, last["w"] / full)
        amps = pack.amps(u, volts)
        used += amps * (now - then) / 3600
        then = now
        want = pack.volts(u, a.start - DROP_PER_AH * used)
        volts += max(-0.10, min(0.10, want - volts))         # at most 0.1 V a step, about 1.3% of full speed
        full = pack.full_speed(volts)
        for i in range(1, 5):
            subprocess.run([px, "set", f"SIM_GZ_EC_MAX{i}", str(round(full))], capture_output=True)
        if out:
            out.write(f"{now - t0:.2f},{u:.3f},{amps:.2f},{volts:.3f},{full:.0f}\n")
            out.flush()


if __name__ == "__main__":
    main()
