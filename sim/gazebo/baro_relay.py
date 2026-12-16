"""Put the real drone's barometer error into the simulator (wiki problem S27).

In WSL, beside a simulator whose drone model gives its pressure sensor the topic "baro_true" (variants/qav250_logs*):
    python3 sim/gazebo/baro_relay.py --world shirt_lawn --mode off|table|trace [--seed 1] [--trace FILE] [--csv FILE]
Reads the true pressure, adds the error and publishes it under the name PX4 listens to. Must run before PX4 starts its
checks, or PX4 finds no barometer. Modes: off passes the reading on unchanged; table draws the error of baro_error.json from
height, thrust and the seed; trace plays back an error over time since lift-off (two columns: seconds, metres).
    python3 sim/gazebo/baro_relay.py --test        checks the table's draws without Gazebo
"""
import argparse
import json
import math
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools/flight_model"))


def interp(x, xs, ys):
    if x <= xs[0]:
        return ys[0]
    for a, b, p, q in zip(xs, xs[1:], ys, ys[1:]):
        if x <= b:
            return p + (q - p) * (x - a) / (b - a)
    return ys[-1]


class Error:
    """Reading minus true height, in metres."""

    def __init__(self, table, seed):
        self.t, self.r = table, random.Random(seed)
        self.scatter = self.drift = 0.0

    def step(self, dt, height, weight_share):
        t = self.t
        ground = height < t["ground"]["below_m"]
        if weight_share < 0.02:                       # motors still: the sensor is steady to 0.07 m (finding 187)
            middle, sd = 0.0, 0.03
        elif ground:
            middle, sd = max(t["ground"]["lowest"], t["ground"]["per_weight"] * max(0.0, weight_share - t["ground"]["from_weight"])), t["scatter_sd_m"][0] * min(1.0, 2 * weight_share)
        else:
            middle, sd = interp(height, t["air_height_m"], t["air_error_m"]), interp(height, t["scatter_height_m"], t["scatter_sd_m"])
        k = math.exp(-dt / t["scatter_tau_s"])
        self.scatter = k * self.scatter + math.sqrt(1 - k * k) * self.r.gauss(0, sd)
        k = math.exp(-dt / t["drift_tau_s"])
        self.drift = 0.0 if ground else k * self.drift + math.sqrt(1 - k * k) * self.r.gauss(0, t["drift_sd_m"])
        self.drift = max(-t["drift_max_m"], min(t["drift_max_m"], self.drift))
        return middle + self.scatter + self.drift


def test():
    table, ok = json.loads((HERE / "baro_error.json").read_text()), True
    for name, h, w, want in (("motors still", 0.0, 0.0, 0.0), ("ground, 0.41 of the weight", 0.0, 0.41, -0.68), ("ground, 0.56 of the weight", 0.0, 0.56, -1.22), ("ground, 0.9 of the weight", 0.0, 0.9, -2.2),
                             ("0.2 m up", 0.2, 1.0, interp(0.2, table["air_height_m"], table["air_error_m"])), ("0.9 m up", 0.9, 1.0, -0.7), ("2 m up", 2.0, 1.0, -0.8)):
        e, v = Error(table, 5), []
        for _ in range(10000):
            v.append(e.step(2.0, h, w))
        m = sum(v) / len(v)
        good = abs(m - want) < 0.1
        ok &= good
        print("ok  " if good else "FAIL", f"{name:28s} middle {m:+.2f} wanted {want:+.2f}  sd {math.sqrt(sum((x - m) ** 2 for x in v) / len(v)):.2f}")
    sys.exit(0 if ok else 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--world")
    ap.add_argument("--mode", default="table")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--trace", default="")
    ap.add_argument("--csv", default="")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        test()
    from gz.msgs10.actuators_pb2 import Actuators
    from gz.msgs10.fluid_pressure_pb2 import FluidPressure
    from gz.msgs10.pose_v_pb2 import Pose_V
    from gz.transport13 import AdvertiseMessageOptions, Node  # noqa: F401
    from voltage import Pack
    pack, table = Pack(), json.loads((HERE / "baro_error.json").read_text())
    weight = pack.mass * 9.80665
    trace = [[float(v) for v in l.split(",")[:2]] for l in open(a.trace).read().splitlines()[1:]] if a.trace else []
    S = {"z": None, "z0": None, "w2": 0.0, "t": None, "lift": None, "n": 0}
    err, node = Error(table, a.seed), Node()
    pub = node.advertise(f"/world/{a.world}/model/qav250_0/link/base_link/sensor/air_pressure_sensor/air_pressure", FluidPressure)
    out = open(a.csv, "w") if a.csv else None
    if out:
        out.write("sim_s,true_height_m,weight_share,error_m\n")

    def pose(m):
        for p in m.pose:
            if p.name == "qav250_0":
                S["z"] = p.position.z
                if S["z0"] is None or S["w2"] == 0.0:
                    S["z0"] = p.position.z
                return

    def motors(m):
        S["w2"] = sum(v * v for v in m.velocity)

    def baro(m):
        t = m.header.stamp.sec + m.header.stamp.nsec * 1e-9
        dt = 0.02 if S["t"] is None else max(0.0, t - S["t"])
        S["t"] = t
        h = 0.0 if S["z"] is None else S["z"] - S["z0"]
        share = pack.kt * S["w2"] / weight
        if h > 0.06 and S["lift"] is None:
            S["lift"] = t
        if a.mode == "table":
            e = err.step(dt, h, share)
        elif a.mode == "trace":
            # before lift-off the table's ground error; after it the measured one
            e = interp(t - S["lift"], [r[0] for r in trace], [r[1] for r in trace]) if S["lift"] is not None else err.step(dt, h, share)
        else:
            e = 0.0
        m.pressure -= table["pa_per_m"] * e
        pub.publish(m)
        S["n"] += 1
        if out and S["n"] % 10 == 0:
            out.write(f"{t:.2f},{h:.3f},{share:.3f},{e:.3f}\n")
            out.flush()

    node.subscribe(Pose_V, f"/world/{a.world}/pose/info", pose)
    node.subscribe(Actuators, "/qav250_0/command/motor_speed", motors)
    node.subscribe(FluidPressure, "/baro_true", baro)
    print("baro_relay:", a.mode, "seed", a.seed, flush=True)
    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()
