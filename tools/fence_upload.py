"""Upload a QGroundControl plan file's geofence to PX4 and read it back (docs/SIM_PLAN.md phase 10, step 1 check).

    python3 tools/fence_upload.py <file.plan> [connection, default udpin:0.0.0.0:14550] [--clear]

Uses pymavlink (WSL: pymavlink 2.4.50). Sends the plan's inclusion polygons as a fence mission
(MAV_CMD_NAV_FENCE_POLYGON_VERTEX_INCLUSION items), reads the fence back from PX4 and compares every vertex.
--clear removes the fence instead. Prints counts and differences in metres only, never coordinates (the plan files
made from the owner's KML locate the house).
In the simulation, run_sim.sh --no-qgc leaves PX4's own ground-station link sending to UDP 14550 on WSL's side.
"""
import json
import math
import sys
import time

from pymavlink import mavutil

FENCE = mavutil.mavlink.MAV_MISSION_TYPE_FENCE


def connect(url):
    m = mavutil.mavlink_connection(url, source_system=245, source_component=190)
    if not m.wait_heartbeat(timeout=20):
        sys.exit(f"no heartbeat on {url}")
    return m


def items_from_plan(plan):
    out = []
    for poly in plan["geoFence"]["polygons"]:
        cmd = (mavutil.mavlink.MAV_CMD_NAV_FENCE_POLYGON_VERTEX_INCLUSION if poly.get("inclusion", True)
               else mavutil.mavlink.MAV_CMD_NAV_FENCE_POLYGON_VERTEX_EXCLUSION)
        for lat, lon in poly["polygon"]:
            out.append((cmd, len(poly["polygon"]), lat, lon))
    return out


def upload(m, items):
    m.mav.mission_count_send(m.target_system, m.target_component, len(items), FENCE)
    sent = set()
    t0 = time.time()
    while time.time() - t0 < 30:
        msg = m.recv_match(type=["MISSION_REQUEST_INT", "MISSION_REQUEST", "MISSION_ACK"], blocking=True, timeout=5)
        if msg is None:
            continue
        if getattr(msg, "mission_type", FENCE) != FENCE:
            continue
        if msg.get_type() == "MISSION_ACK":
            return msg.type == mavutil.mavlink.MAV_MISSION_ACCEPTED, msg.type, len(sent)
        k = msg.seq
        cmd, n, lat, lon = items[k]
        m.mav.mission_item_int_send(m.target_system, m.target_component, k, mavutil.mavlink.MAV_FRAME_GLOBAL, cmd,
                                    0, 1, float(n), 0, 0, 0, int(round(lat * 1e7)), int(round(lon * 1e7)), 0.0, FENCE)
        sent.add(k)
    return False, None, len(sent)


def download(m):
    m.mav.mission_request_list_send(m.target_system, m.target_component, FENCE)
    msg = m.recv_match(type="MISSION_COUNT", blocking=True, timeout=10)
    if msg is None:
        return None
    out = []
    for k in range(msg.count):
        for _ in range(3):
            m.mav.mission_request_int_send(m.target_system, m.target_component, k, FENCE)
            it = m.recv_match(type="MISSION_ITEM_INT", blocking=True, timeout=3)
            if it is not None and it.seq == k:
                out.append((it.command, int(it.param1), it.x / 1e7, it.y / 1e7))
                break
        else:
            return out
    m.mav.mission_ack_send(m.target_system, m.target_component, mavutil.mavlink.MAV_MISSION_ACCEPTED, FENCE)
    return out


def metres(a, b):
    dlat = math.radians(b[0] - a[0])
    dlon = math.radians(b[1] - a[1]) * math.cos(math.radians(a[0]))
    return 6371000.0 * math.hypot(dlat, dlon)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    url = args[1] if len(args) > 1 else "udpin:0.0.0.0:14550"
    m = connect(url)
    if "--clear" in sys.argv:
        m.mav.mission_clear_all_send(m.target_system, m.target_component, FENCE)
        ack = m.recv_match(type="MISSION_ACK", blocking=True, timeout=10)
        print(f"fence cleared: {ack is not None and ack.type == 0}")
        return
    plan = json.load(open(args[0], encoding="utf-8"))
    items = items_from_plan(plan)
    ok, code, n = upload(m, items)
    print(f"upload of {len(plan['geoFence']['polygons'])} polygons, {len(items)} vertices: "
          f"{'accepted' if ok else 'NOT accepted'} (ack {code}, {n} items requested by PX4)")
    back = download(m)
    if back is None:
        print("read back: no reply")
        return
    worst = max((metres(a[2:], b[2:]) for a, b in zip(items, back)), default=float("nan"))
    same_cmds = all(a[0] == b[0] and a[1] == b[1] for a, b in zip(items, back))
    print(f"read back {len(back)} vertices; commands and vertex counts match: {same_cmds and len(back) == len(items)}; "
          f"largest vertex difference {worst:.3f} m")


if __name__ == "__main__":
    main()
