"""The height taken from the picture (node/src/control/altitude_hold.*, VisualHeight), replayed over flown take-off sets with other rules and
compared with the simulator's true height (wiki problem F21). Open loop: the drone's path is as flown, only the estimate differs.

In WSL, from the repo:  nice -n 19 python3 -P tools/one_button/height_replay.py SET[/CASE] ...
Each flight is read as flown, and once more with an added crouch (0.6 m down over 1 s, twice) drawn into the boxes from the true geometry.
err: what the node would take its height to be, less the true one. +0.5 means the drone sinks half a metre too low."""
import csv
import glob
import json
import math
import os
import sys

import numpy as np
from pyulog import ULog

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CACHE = "/tmp/height_replay2"
W, H, FX, MOUNT, ABOVE, PERSON, MID = 960, 1280, 979.8, -11.62, 0.045, 1.72, 0.55 * 1.72
D = math.degrees


def flight(d):
    """one row a picture of the locked person: time, the autopilot's camera height, the true one, pitch, box"""
    f = f"{CACHE}/{'_'.join(d.split('/')[-2:])}.npy"
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(d + "/flight.ulg"):
        return np.load(f)
    run = [p for p in glob.glob(d + "/run_*.csv") if not p.endswith(("_vision.csv", "_gf.csv"))][0]
    track = {r["frame_id"] for r in csv.DictReader(open(run)) if r["state"] == "tracking"}
    u = {(x.name, x.multi_id): x.data for x in ULog(d + "/flight.ulg", ["vehicle_local_position_groundtruth", "vehicle_local_position", "vehicle_attitude"]).data_list}
    g, p, a = u["vehicle_local_position_groundtruth", 0], u["vehicle_local_position", 0], u["vehicle_attitude", 0]
    pitch = np.degrees(np.arcsin(np.clip(2 * (a["q[0]"] * a["q[2]"] - a["q[3]"] * a["q[1]"]), -1, 1)))
    rows = []
    for r in csv.DictReader(open(run[:-4] + "_vision.csv")):
        if r["seq"] not in track or r["locked_seen"] != "1" or not r["tracks"]:
            continue
        for q in r["tracks"].replace("|", ";").replace(" ", ";").split(";"):
            q = q.split(":")
            if q[0] == r["locked_id"] and len(q) > 4:
                rows.append([float(r["stamp_s"]), *map(float, q[1:5])])
    rows = np.array(rows)
    t = rows[:, 0]
    at = lambda x, v: np.interp(t, x["timestamp"] / 1e6, v)  # noqa: E731
    yaw = np.degrees(np.unwrap(np.arctan2(2 * (a["q[0]"] * a["q[3]"] + a["q[1]"] * a["q[2]"]), 1 - 2 * (a["q[2]"] ** 2 + a["q[3]"] ** 2))))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import takeoff_case as tc
    who = json.load(open(d + "/result.json"))["case"]["person"]
    n0, e0 = tc.where(who, t - 0.25)
    n1, e1 = tc.where(who, t + 0.25)
    out = np.column_stack([t, -at(p, p["z"]) + ABOVE, np.median(g["z"][:50]) - at(g, g["z"]) + ABOVE, at(a, pitch), rows[:, 1:],
                           at(p, p["x"]), at(p, p["y"]), at(a, yaw), np.hypot(n1 - n0, e1 - e0) / 0.5])
    os.makedirs(CACHE, exist_ok=True)
    np.save(f, out)
    return out


def replay(F, rule, crouch=()):
    """the node's estimate picture by picture; rule: {"small": a small step "higher" needs the width too, "tol": how well it must fit, "tau_down"}"""
    tol, tau = rule.get("tol", 0.2), 1.0
    n, bias, last, low = 0, 0.0, None, None
    widths, width, err = [], 0.0, []
    past, upright, walked, shown, agree, after_gap, alarms = [], True, 0, [], 0, False, 0
    mid = lambda Q, i: float(np.median([q[i] for q in Q]))  # noqa: E731
    for t, auto, true, pitch, cx, cy, w, h, north, east, yaw, _walks in F:
        y1, y2 = cy - h / 2, cy + h / 2
        tilt = pitch + MOUNT
        feet = math.atan((y2 - H / 2) / FX) - math.radians(tilt)
        down = max([0.0] + [dn * max(0.0, min(1.0, t - F[0, 0] - a, b - t + F[0, 0])) for a, b, dn in crouch])
        if down and 0.05 < feet < 1.4:
            # the same feet, the head lower: rows from the true height and the distance it gives
            dist = true / math.tan(feet)
            y1 = max(y1, H / 2 + FX * math.tan(math.atan(math.tan(feet) - (PERSON - down) / dist) + math.radians(tilt)))
        whole = y1 > 3 and y2 < H - 3 and cx - w / 2 > 3 and cx + w / 2 < W - 3
        use = auto - (bias if n >= 15 else 0.0)
        if whole:
            head = math.atan((y1 - H / 2) / FX) - math.radians(tilt)
            if D(feet - head) >= 6 and 3 < D(feet) < 85 and D(head) > -85 and math.tan(feet) - math.tan(head) > 0.05:
                tall = PERSON / (math.tan(feet) - math.tan(head))
                pic = tall * math.tan(feet)
                dn = math.radians(-tilt)
                wide = (FX * width / w - (pic - MID) * math.sin(dn)) / math.cos(dn) if width else -1
                fits = wide > 0 and abs(wide - tall) <= tol * tall
                d = auto - pic
                fast = rule.get("fast")
                if fast and n >= 15:
                    # "higher than believed" only from somebody known to be upright: walking, or seen on without a sudden loss of height
                    if past and t - past[-1][0] > 1.0:
                        past, upright, after_gap = [], False, True
                    here = max(0.3, auto - bias) / math.tan(feet)
                    az = math.radians(yaw) + math.atan2((cx - W / 2) / FX, math.cos(-math.radians(tilt)) - (y2 - H / 2) / FX * math.sin(-math.radians(tilt)))
                    past.append((t, pic, auto, bias, north + here * math.cos(az), east + here * math.sin(az), math.log((y2 - y1) / max(1.0, w))))
                    while past[0][0] < t - 4.0:
                        past.pop(0)
                    now, then = [q for q in past if q[0] >= t - 0.4], [q for q in past if q[0] <= t - 1.5]
                    then_w = [q for q in past if t - 1.7 <= q[0] <= t - 1.3]
                    if len(now) >= 3 and len(then_w) >= 3:
                        v = math.hypot(mid(now, 4) - mid(then_w, 4), mid(now, 5) - mid(then_w, 5)) / 1.3
                        walked = walked + 1 if v > rule.get("walk", 0.6) else 0
                    if upright and len(now) >= 3 and len(then) >= 5:
                        b0 = then[-1][3]
                        seem = lambda Q: float(np.median([math.log(max(0.3, q[2] - b0) / q[1]) for q in Q]))  # noqa: E731
                        # their shape, height over width: the barometer, the pitch and the distance do not change it, turning round does not change
                        # the height they show; a crouch or hidden legs change both
                        lately = [q for q in past if q[0] >= t - rule.get("shape_s", 0.7)]
                        squat = mid(then, 6) - mid(lately, 6) if rule.get("shape") else 9.0
                        if seem(now) - seem(then) < -fast and squat > rule.get("shape", 0.0):
                            alarms += 1
                            upright, bias, walked = False, max(bias, b0), 0
                    elif not upright and rule.get("rise") and len(now) >= 3 and len(then) >= 5:
                        # stood up again: as sudden as the crouch, and the height they show fits what is believed
                        b0 = bias
                        seem = lambda Q: float(np.median([math.log(max(0.3, q[2] - b0) / q[1]) for q in Q]))  # noqa: E731
                        if seem(now) - seem(then) > fast and seem(now) > -rule["rise"]:
                            upright = True
                    agree = agree + 1 if auto - pic > bias - 0.15 else 0
                    if not upright and rule.get("agree") and after_gap and agree >= rule["agree"]:
                        upright = True          # seen anew, and for a second as tall as they should be
                    if walked >= rule.get("for", 8):
                        upright = True
                    after_gap = after_gap and not upright
                    shown.append(not upright)
                    if d < bias and not upright:
                        low, last = None, t
                        err.append((t, auto - bias - true, down))
                        continue
                higher = d < bias
                if n < 15:
                    bias = (bias * n + d) / (n + 1)
                    n += 1
                    last = t
                elif abs(d - bias) > 0.6:
                    if higher and not fits:
                        if low and low[1] > bias:
                            low = None
                    else:
                        if low and (abs(d - low[1]) > 0.3 or t - low[3] > 1.0):
                            low = None
                        low = low or [0, 0.0, t, t]
                        low = [low[0] + 1, (low[1] * low[0] + d) / (low[0] + 1), low[2], t]
                        if low[0] >= 8 and t - low[2] >= (2.0 if higher else 1.0):
                            bias, last, low = low[1], t, None
                else:
                    low = None
                    if not (rule.get("small") and higher and not fits):
                        dt = min(max(t - last, 0.0), 0.5)
                        k = rule.get("tau_down", tau) if higher else tau
                        bias += dt / (k + dt) * (d - bias)
                    last = t
                ground = use / math.tan(feet) if use > 0 else -1
                if ground > 0 and abs(ground - tall) <= 0.35 * ground:
                    widths.append(w * ((ground + 0.3) * math.cos(dn) + (use - MID) * math.sin(dn)) / FX)
                    widths = widths[-rule.get("keep", 90):]
                    if len(widths) >= 20:
                        width = float(np.median(widths))
        if n >= 15:
            err.append((t, auto - bias - true, down))
    replay.alarms = alarms
    replay.short = 100.0 * float(np.mean(shown)) if shown else 0.0
    return np.array(err)


RULES = {"as it is": {}, "flown: height 13%": {"fast": 0.14, "for": 15, "rise": 0.15, "agree": 15},
         "height 0.14, shape 0.1": {"fast": 0.14, "shape": 0.1, "for": 15, "rise": 0.15, "agree": 15},
         "height 0.14, shape 0.15": {"fast": 0.14, "shape": 0.15, "for": 15, "rise": 0.15, "agree": 15},
         "height 0.14, shape 0.2": {"fast": 0.14, "shape": 0.2, "for": 15, "rise": 0.15, "agree": 15},
         "height 0.18, shape 0.15": {"fast": 0.18, "shape": 0.15, "for": 15, "rise": 0.15, "agree": 15},
         "height 0.18, shape 0.2": {"fast": 0.18, "shape": 0.2, "for": 15, "rise": 0.15, "agree": 15},
         "height 0.1, shape 0.2": {"fast": 0.1, "shape": 0.2, "for": 15, "rise": 0.15, "agree": 15},
         }
# tried first, 2026-12-18, and not enough (the crouch still added 0.4 to 0.7 m in the middle, 2 m at worst: side-on somebody is narrower, so the
# width agrees with the crouch): {"small": 1}, with "tol" 0.15 or 0.12, "tau_down" 3, "keep" 300; then a fast change of their seeming height
# kept as a share of it (0.5 m in the middle, 2 m at worst: the ordinary averaging let the rest through)

def stands(F):
    """an added crouch in each long stand of the wearer, 3 s after it begins"""
    out, since = [], None
    for t, v in zip(F[:, 0] - F[0, 0], F[:, 11]):
        if v < 0.1:
            since = t if since is None else since
        else:
            if since is not None and t - since > 12 and since > 5:
                out.append((since + 3, min(t - 2, since + 23), 0.6))
            since = None
    end = F[-1, 0] - F[0, 0]
    if since is not None and end - since > 12 and since > 5:
        out.append((since + 3, min(end - 2, since + 23), 0.6))
    return out


def sink(e):
    """how far the drone itself would be off its height: it follows the estimate at 0.8 m/s a metre, 0.5 m/s at most (AltitudeHold)"""
    off, out, t0 = 0.0, [], e[0, 0]
    for t, er in e[:, :2]:
        dt, t0 = min(t - t0, 0.5), t
        off += max(-0.5, min(0.5, 0.8 * (er - off))) * dt
        out.append(off)
    return np.array(out)


if __name__ == "__main__":
    root, dirs = REPO + "/sim/flights/takeoff/", []
    for a in sys.argv[1:]:
        dirs += [root + a] if "/" in a else sorted(glob.glob(root + a + "/*_*"))
    dirs = [d for d in dirs if os.path.exists(d + "/flight.ulg") and os.path.exists(d + "/result.json")]
    data = {}
    for d in dirs:
        try:
            F = flight(d)
            if len(F) > 200:
                data["/".join(d.split("/")[-2:])] = F
        except Exception as e:  # noqa: BLE001
            print("left out", d, repr(e)[:90])
    print(len(data), "flights; how far the drone would be below its height (+) as flown, and what an added crouch adds, m")
    for name, rule in RULES.items():
        plain, took, false, real = [], [], [], []
        for n_, F in data.items():
            plain.append(sink(replay(F, rule)))
            (real if n_.startswith("low") else false).append(replay.alarms)
            took.append(replay.short)
        short = []
        for F in data.values():
            c = stands(F)
            if not c:
                continue
            e = replay(F, rule, c)
            base = replay(F, rule)
            m = min(len(e), len(base))
            short.append(float((sink(e)[:m] - sink(base)[:m]).max()))
        A = np.concatenate(plain)
        high = sorted(((100 * float((e < -0.6).mean()), n) for e, n in zip(plain, data) if not n.startswith("low")), reverse=True)[:4]
        print(f"{name:24s} as flown: middle {np.median(A):+.2f}, 5-95% {np.percentile(A, 5):+.2f} {np.percentile(A, 95):+.2f}, worst {A.max():+.2f}, over 0.6 too high {100 * (A < -0.6).mean():.1f}%"
              f" | the crouch adds: middle {np.median(short):+.2f}, worst {max(short):+.2f}, over 0.3 in {sum(s > 0.3 for s in short)} of {len(short)}; taken for short as flown: {np.median(took):.0f}% of the time, {max(took):.0f}% at most")
        if rule:
            print(f"      false alarms, nobody crouched: {sum(false)} in {len(false)} flights ({sum(a > 0 for a in false)} with any); in crouch and wall flights: {real}")
            print("      most time over 0.6 m too high:", ", ".join(f"{n} {v:.0f}%" for v, n in high))
            print("      worst:", ", ".join(f"{n} {v:+.2f}" for v, n in sorted(zip(short, [n for n, F in data.items() if stands(F)]), reverse=True)[:5]))
    for k, F in data.items():
        if k.startswith("low") or "-v" in os.environ.get("SHOW", ""):      # real crouches and walls: how far below its height the drone would be
            print(f"  {k:18s}", " | ".join(f"{n}: {e.max():+.2f} to {e.min():+.2f}" for n, rule in RULES.items() for e in [sink(replay(F, rule))]))
