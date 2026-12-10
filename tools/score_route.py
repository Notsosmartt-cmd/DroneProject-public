"""Record and score route flights in the Gazebo copies (docs/SIM_PLAN.md phase 10A, step 5).

Record the drone's true position from Gazebo (WSL, system python3 with the Gazebo Harmonic bindings; stop with
Ctrl-C or SIGTERM, or give seconds):
    GZ_PARTITION=px4sim python3 -I tools/score_route.py record <world> <track.csv> [seconds] [model]
Score one flight (any python, standard library only):
    python3 -I tools/score_route.py score <scene> <route.json> <track.csv> [--json out.json]
Sum up a set of scores:
    python3 -I tools/score_route.py summary <score.json> ...

The track is Gazebo's own pose of the drone (truth), not PX4's estimate, so the simulated GPS wander shows as track
error. Shapes are the ones the world collides with (make_world.layout_shapes with the scene's build choices).
- nearest approach: least distance from the drone's centre to the surface of any shape, over the whole airborne track
  (take-off and hover included);
- contact: a sample closer than DRONE_RADIUS to a shape (the x500's motor arm, 0.25 m, plus half a 10-inch propeller);
- time: from the last moment within 0.75 m of the route's start before the drone reaches the goal (within 1 m of it)
  to the first moment within 0.75 m of the route's end after it;
- track error: distance from the drone's centre to the route line, horizontal, over that time; height error against
  the route height; horizontal speed (from positions 0.5 s apart).
Pass for one flight: no contact, and the nearest approach above the route's margin.
"""
import json
import math
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DRONE_RADIUS = 0.38


def record(world, out, seconds=None, model="x500_mono_cam_0"):
    import signal
    import threading
    import time
    from gz.msgs10.pose_v_pb2 import Pose_V
    from gz.transport13 import Node

    lock = threading.Lock()
    rows = []
    last = [-1.0]

    def on_poses(msg):
        t = msg.header.stamp.sec + msg.header.stamp.nsec * 1e-9
        if t - last[0] < 0.05:                       # 20 per simulated second is plenty
            return
        for p in msg.pose:
            if p.name == model:
                q = p.orientation
                yaw = math.degrees(math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z)))
                with lock:
                    rows.append(f"{t:.3f},{time.time():.3f},{p.position.x:.3f},{p.position.y:.3f},{p.position.z:.3f},{yaw:.1f}")
                last[0] = t
                break

    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    node = Node()
    topic = f"/world/{world}/pose/info"
    if not node.subscribe(Pose_V, topic, on_poses):
        sys.exit(f"subscribe failed: {topic}")
    stop.wait(float(seconds) if seconds else None)
    with lock:
        Path(out).write_text("sim_s,wall_s,x,y,z,yaw_deg\n" + "\n".join(rows) + "\n", encoding="utf-8")
    print(f"recorded {len(rows)} poses of {model} to {out}")


def read_track(path):
    rows = []
    for line in Path(path).read_text(encoding="utf-8").splitlines()[1:]:
        if line.strip():
            rows.append(tuple(float(v) for v in line.split(",")))
    return rows


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def pct(v, q):
    v = sorted(v)
    return v[min(len(v) - 1, int(q * (len(v) - 1) + 0.5))] if v else float("nan")


def score(scene, route_path, track_path):
    sys.path.insert(0, str(REPO / "sim" / "gazebo"))
    sys.path.insert(0, str(REPO / "tools"))
    import make_world as mw
    from plan_route import nearest_shape

    route = json.loads(Path(route_path).read_text(encoding="utf-8"))
    layout = mw.load_layout(scene)
    build = mw.SCENE_BUILD.get(scene, {})
    shapes = mw.layout_shapes(layout, 0.0, build.get("min_box", 0.0), build.get("crowns", "slices"))
    ground = mw.LayoutGround(layout)
    pts = [tuple(p) for p in route["points"]]
    goal = tuple(route.get("goal", pts[len(pts) // 2]))
    track = read_track(track_path)
    if not track:
        return {"route": str(route_path), "error": "empty track"}
    near = []
    airborne = []
    for r in track:
        g = ground.height(r[2], r[3]) or 0.0
        if r[4] - g > 0.3:
            airborne.append(r)
    for r in airborne:
        near.append(nearest_shape(shapes, r[2], r[3], r[4]))
    i_goal = next((k for k, r in enumerate(track) if math.hypot(r[2] - goal[0], r[3] - goal[1]) <= 1.0), None)
    out = {"scene": scene, "route": Path(route_path).name, "track": Path(track_path).name, "margin_m": route.get("margin_m"),
           "height_m": route.get("height_m"), "planned_length_m": route.get("length_m"), "samples": len(track),
           "airborne_samples": len(airborne),
           "nearest_approach_m": round(min(near), 3) if near else None,
           "contacts": sum(1 for d in near if d < DRONE_RADIUS), "reached_goal": i_goal is not None}
    if near:
        k = near.index(min(near))
        out["nearest_at_sim_s"] = round(airborne[k][0], 2)
    if i_goal is not None:
        i0 = max((k for k in range(i_goal) if math.hypot(track[k][2] - pts[0][0], track[k][3] - pts[0][1]) <= 0.75), default=0)
        i1 = next((k for k in range(i_goal, len(track)) if math.hypot(track[k][2] - pts[-1][0], track[k][3] - pts[-1][1]) <= 0.75), None)
        out["completed"] = i1 is not None
        i1 = i1 if i1 is not None else len(track) - 1
        seg = track[i0:i1 + 1]
        err = [min(seg_dist((r[2], r[3]), a, b) for a, b in zip(pts, pts[1:])) for r in seg]
        herr = [abs(r[4] - route["height_m"]) for r in seg]
        speeds = []
        j = 0
        for k, r in enumerate(seg):
            while j < k and r[0] - seg[j][0] > 0.5:
                j += 1
            if r[0] - seg[j][0] >= 0.45:
                speeds.append(math.hypot(r[2] - seg[j][2], r[3] - seg[j][3]) / (r[0] - seg[j][0]))
        flown = sum(math.hypot(b[2] - a[2], b[3] - a[3]) for a, b in zip(seg, seg[1:]))
        out.update({"time_sim_s": round(seg[-1][0] - seg[0][0], 1), "time_wall_s": round(seg[-1][1] - seg[0][1], 1),
                    "flown_m": round(flown, 1), "track_error_median_m": round(pct(err, 0.5), 3),
                    "track_error_95_m": round(pct(err, 0.95), 3), "track_error_max_m": round(max(err), 3),
                    "height_error_max_m": round(max(herr), 3), "speed_max_m_s": round(max(speeds), 2) if speeds else None,
                    "least_ground_clearance_m": round(min(r[4] - (ground.height(r[2], r[3]) or 0.0) for r in seg), 2)})
    m = route.get("margin_m") or 0.0
    out["passed"] = bool(out["contacts"] == 0 and out["nearest_approach_m"] is not None and out["nearest_approach_m"] > m
                         and out.get("completed", False))
    return out


def summary(paths):
    rows = [json.loads(Path(p).read_text(encoding="utf-8")) for p in paths]
    ok = sum(1 for r in rows if r.get("passed"))
    near = [r["nearest_approach_m"] for r in rows if r.get("nearest_approach_m") is not None]
    err95 = [r["track_error_95_m"] for r in rows if "track_error_95_m" in r]
    errmax = [r["track_error_max_m"] for r in rows if "track_error_max_m" in r]
    print(f"{ok} of {len(rows)} passed; contacts {sum(r.get('contacts', 0) for r in rows)}; nearest approach "
          f"{min(near):.2f} m worst, {pct(near, 0.5):.2f} m median; track error 95th percentile {max(err95):.2f} m worst "
          f"(median of runs {pct(err95, 0.5):.2f}), largest {max(errmax):.2f} m; speed max "
          f"{max(r.get('speed_max_m_s') or 0 for r in rows):.2f} m/s; height error max {max(r.get('height_error_max_m', 0) for r in rows):.2f} m")
    for r in rows:
        print(f"  {r['route']}: {'pass' if r.get('passed') else 'FAIL'}, nearest {r.get('nearest_approach_m')} m, contacts "
              f"{r.get('contacts')}, time {r.get('time_sim_s')} s sim / {r.get('time_wall_s')} s real, flown {r.get('flown_m')} m "
              f"of {r.get('planned_length_m')}, track error median {r.get('track_error_median_m')} / 95% {r.get('track_error_95_m')} / "
              f"max {r.get('track_error_max_m')} m, speed max {r.get('speed_max_m_s')} m/s")


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "record":
        record(sys.argv[2], sys.argv[3], *(sys.argv[4:6]))
    elif cmd == "score":
        args = sys.argv[2:]
        out_json = None
        if "--json" in args:
            k = args.index("--json")
            out_json = args[k + 1]
            del args[k:k + 2]
        r = score(*args[:3])
        print(json.dumps(r))
        if out_json:
            Path(out_json).write_text(json.dumps(r, indent=1), encoding="utf-8")
    elif cmd == "summary":
        summary(sys.argv[2:])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
