"""Fit the simulated QAV250 to the real flight logs (wiki problem S7; the law is finding 190's).

    tools/flight_evidence/.venv/Scripts/python.exe tools/flight_model/fit.py [--hold-out 30,34] [--record FILE]

From the Altitude and Stabilized flights of 2026-12-13 and 14, while the drone is in the air:
  push per kilogram   f = k u^2 V^p          u = rms motor command 0..1, V = pack volts (p free; with p = 2 for comparison)
  thrust direction    degrees forward of the body's up axis
  battery             V = V0 - R I, and I = I0 + c (u V)^3
then the numbers the Gazebo model and PX4 need (model_numbers). Flights held out are only used to test the fit.
Reads the logs on this machine (data/flight-review-*, not in git).
"""
import argparse
import glob
import hashlib
import json
import re
from pathlib import Path

import numpy as np
from pyulog import ULog

G = 9.80665
# in the air, seconds from the log's first motor sample; each ends at least 0.3 s before the kill (finding 190)
AIR = {13: (2.0, 3.3), 23: (8.5, 12.1), 27: (6.5, 9.3), 28: (5.5, 7.2), 29: (7.0, 8.4), 30: (5.5, 10.9), 32: (11.2, 12.7), 34: (11.0, 31.5)}
MASS = 0.73                    # kg, an estimate; the law is per kilogram, so hover and climb do not depend on it
MOTOR_CONSTANT = 1.3007e-06    # N/(rad/s)^2, the model's since 2026-12-09


def files():
    return {int(re.search(r"log_(\d+)", s)[1]): s for s in glob.glob("data/flight-review*/**/log_*.ulg", recursive=True)}


def get(u, name):
    return next((d.data for d in u.data_list if d.name == name and d.multi_id == 0), None)


def blocks(path, a, b):
    """Half-second blocks in the air: u, V, f, tilt; and every 0.1 s sample before the window's end for the battery."""
    u = ULog(path)
    m, sc, bt = get(u, "actuator_motors"), get(u, "sensor_combined"), get(u, "battery_status")
    t0 = float(m["timestamp"][0])
    t = lambda d: (d["timestamp"] - t0) / 1e6  # noqa: E731
    g = np.arange(0, b, 0.1)
    cmd = np.sqrt(np.mean([np.interp(g + 0.05, t(m), np.nan_to_num(m[f"control[{i}]"])) ** 2 for i in range(4)], 0))
    V, I = (np.interp(g + 0.05, t(bt), bt[k]) for k in ("voltage_v", "current_a"))
    acc = np.stack([sc[f"accelerometer_m_s2[{i}]"] for i in range(3)], 1)
    bi = np.digitize(t(sc), g) - 1
    A = np.array([acc[bi == k].mean(0) if (bi == k).any() else [np.nan] * 3 for k in range(len(g))])
    rows, ks = [], np.where(g >= a)[0]
    for j in range(0, len(ks) - 4, 5):
        s = ks[j:j + 5]
        x, z = A[s, 0].mean(), -A[s, 2].mean()
        rows.append((cmd[s].mean(), V[s].mean(), np.hypot(A[s, 0], A[s, 2]).mean(), np.degrees(np.arctan2(x, z))))
    return np.array(rows), np.stack([cmd, V, I], 1)


def fit(B, S):
    r = np.vstack(list(B.values()))
    u, V, f, tilt = r.T
    k = float(np.exp(np.mean(np.log(f) - 2 * np.log(u * V))))
    X = np.stack([np.ones(len(u)), np.log(V)], 1)
    c = np.linalg.lstsq(X, np.log(f) - 2 * np.log(u), rcond=None)[0]
    R, V0 = [], {}
    for n, s in S.items():
        p = np.polyfit(s[:, 2], s[:, 1], 1)
        R.append(-p[0])
        V0[n] = round(float(p[1]), 2)
    s = np.vstack(list(S.values()))
    cur = np.linalg.lstsq(np.stack([np.ones(len(s)), (s[:, 0] * s[:, 1]) ** 3], 1), s[:, 2], rcond=None)[0]
    return {"k": k, "tilt_deg": float(tilt.mean()), "free_k": float(np.exp(c[0])), "free_p": float(c[1]), "R_ohm": float(np.median(R)),
            "V0": V0, "I0_a": float(cur[0]), "c_a_v3": float(cur[1]), "I_rms_a": float(np.sqrt(np.mean((cur[0] + cur[1] * (s[:, 0] * s[:, 1]) ** 3 - s[:, 2]) ** 2)))}


def model_numbers(p, mass=MASS):
    full = lambda v: float(np.sqrt(mass * p["free_k"] * v ** p["free_p"] / (4 * MOTOR_CONSTANT)))  # noqa: E731
    return {"mass_kg": mass, "motorConstant": MOTOR_CONSTANT, "full_speed_rad_s": "sqrt(mass * free_k * V^free_p / (4 * motorConstant))", "rotor_pitch_rad": float(np.radians(p["tilt_deg"])),
            "SIM_GZ_EC_MAX": {f"{v:.1f} V": round(full(v)) for v in (12.4, 12.0, 11.5, 11.0, 10.5, 10.2)},
            "hover_command": {f"{v:.1f} V": round(float(np.sqrt(G / (p["free_k"] * v ** p["free_p"]))), 3) for v in (12.4, 12.0, 11.5, 11.0, 10.5, 10.2)}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hold-out", default="")
    ap.add_argument("--record", default="")
    a = ap.parse_args()
    out = {int(v) for v in a.hold_out.split(",") if v}
    F = files()
    B, S = {}, {}
    for n, (x, y) in AIR.items():
        B[n], S[n] = blocks(F[n], x, y)
    used = [n for n in AIR if n not in out]
    p = fit({n: B[n] for n in used}, {n: S[n] for n in used})
    err = lambda n, q: B[n][:, 2] - q["free_k"] * B[n][:, 0] ** 2 * B[n][:, 1] ** q["free_p"]  # noqa: E731
    err2 = lambda n, q: B[n][:, 2] - q["k"] * (B[n][:, 0] * B[n][:, 1]) ** 2  # noqa: E731
    left = []
    for n in used:
        q = fit({i: B[i] for i in used if i != n}, {i: S[i] for i in used if i != n})
        left += list(err(n, q))
    res = {"flights_fitted": used, "flights_held_out": sorted(out), "law": p, "model": model_numbers(p),
           "left_one_out_rms_m_s2": round(float(np.sqrt(np.mean(np.square(left)))), 2),
           "held_out_rms_m_s2": {n: round(float(np.sqrt(np.mean(err(n, p) ** 2))), 2) for n in sorted(out)},
           "held_out_rms_with_p_2": {n: round(float(np.sqrt(np.mean(err2(n, p) ** 2))), 2) for n in sorted(out)},
           "held_out_hover_command": {n: {"volts": round(float(B[n][:, 1].mean()), 2), "real": round(float((B[n][:, 0] * np.sqrt(G / B[n][:, 2])).mean()), 3),
                                          "law": round(float(np.sqrt(G / (p["free_k"] * B[n][:, 1].mean() ** p["free_p"]))), 3)} for n in sorted(out)},
           "logs_sha256": {n: hashlib.sha256(Path(F[n]).read_bytes()).hexdigest() for n in AIR}}
    print(json.dumps({k: v for k, v in res.items() if k != "logs_sha256"}, indent=1))
    if a.record:
        Path(a.record).parent.mkdir(parents=True, exist_ok=True)
        Path(a.record).write_text(json.dumps(res, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
