"""Read every setting off the Pixhawk (USB, or the Pi's serial lead) into a QGroundControl .params file, or compare it with one. Only `load` writes.

python tools/px4_params.py save COM3 OUT.params
python tools/px4_params.py compare COM3 WANTED.params     each line of WANTED against the Pixhawk; exit 1 if any differs
python tools/px4_params.py diff A.params B.params         two files, no Pixhawk
python tools/px4_params.py load COM3 WANTED.params BEFORE.params
        first saves every setting to BEFORE.params (a new file), then writes WANTED's and reads each back. Propellers off, the owner's yes
        (wiki H12). Never while armed. To go back: load BEFORE.params, into another new file. Some settings count only after a restart.

Needs pymavlink and pyserial and the port free. The PC has neither package (2026-12-18); the Pi has both, over its lead to TELEM2:
    scp tools/px4_params.py to the Pi, then ~/venvs/mavproxy/bin/python px4_params.py save /dev/serial0 OUT.params"""
import struct
import sys
import time


def load(path):
    out = {}
    for line in open(path, encoding="utf-8"):
        f = line.split("#")[0].split()
        if len(f) == 5:
            out[f[2]] = (float(f[3]), int(f[4]))
    return out


def same(a, b):
    return abs(a - b) <= 1e-5 * max(1.0, abs(a), abs(b))


def value(p):
    """PX4 sends whole numbers as the float's bytes."""
    return float(struct.unpack("<i", struct.pack("<f", p.param_value))[0]) if p.param_type in (1, 2, 3, 4, 5, 6) else p.param_value


def read_all(port):
    from pymavlink import mavutil
    m = mavutil.mavlink_connection(port, baud=921600 if "serial0" in port else 115200, source_system=255, source_component=190)
    hb = m.wait_heartbeat(timeout=10)
    if hb is None:
        sys.exit(f"no heartbeat on {port}")
    while hb.autopilot != mavutil.mavlink.MAV_AUTOPILOT_PX4:
        hb = m.recv_match(type="HEARTBEAT", blocking=True, timeout=10) or sys.exit("no PX4 heartbeat")
    sysid, comp = hb.get_srcSystem(), hb.get_srcComponent()
    armed = bool(hb.base_mode & mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED)
    print(f"PX4 at system {sysid}, armed: {armed}")
    if armed:
        sys.exit("armed: stop")
    got, count, last = {}, None, time.time()
    m.mav.param_request_list_send(sysid, comp)
    while count is None or len(got) < count:
        p = m.recv_match(type="PARAM_VALUE", blocking=True, timeout=0.5)
        if p is not None and p.param_index < 65535:
            count, last = p.param_count, time.time()
            got[p.param_index] = (p.param_id, value(p), p.param_type)
        elif time.time() - last > 2:
            if time.time() - last > 60:
                sys.exit(f"only {len(got)} of {count} settings came")
            if count is None:
                m.mav.param_request_list_send(sysid, comp)
                continue
            for i in [i for i in range(count) if i not in got][:20]:
                m.mav.param_request_read_send(sysid, comp, b"", i)
    m.close()
    print(f"{len(got)} of {count} settings read")
    return {n: (v, t) for n, v, t in got.values()}


def write(port, want, have):
    from pymavlink import mavutil
    missing = [n for n in want if n not in have or have[n][1] != want[n][1]]
    if missing:
        sys.exit(f"not on this Pixhawk, or of another type: {missing}; nothing written")
    m = mavutil.mavlink_connection(port, baud=921600 if "serial0" in port else 115200, source_system=255, source_component=190)
    hb = m.wait_heartbeat(timeout=10)
    while hb is not None and hb.autopilot != mavutil.mavlink.MAV_AUTOPILOT_PX4:
        hb = m.recv_match(type="HEARTBEAT", blocking=True, timeout=10)
    if hb is None or hb.base_mode & mavutil.mavlink.MAV_MODE_FLAG_SAFETY_ARMED:
        sys.exit("no PX4 heartbeat, or armed: nothing written")
    bad = 0
    for n, (v, kind) in want.items():
        if same(v, have[n][0]):
            continue
        raw = struct.unpack("<f", struct.pack("<i", int(v)))[0] if kind in (1, 2, 3, 4, 5, 6) else v
        back = None
        for _ in range(5):
            m.mav.param_set_send(hb.get_srcSystem(), hb.get_srcComponent(), n.encode(), raw, kind)
            end = time.time() + 1.5
            while time.time() < end and (back is None or not same(back, v)):
                p = m.recv_match(type="PARAM_VALUE", blocking=True, timeout=0.3)
                if p is not None and p.param_id == n:
                    back = value(p)
            if back is not None and same(back, v):
                break
        ok = back is not None and same(back, v)
        bad += not ok
        print(f"  {n:18} {have[n][0]:>12.6g} -> {v:<10.6g} {'ok' if ok else f'NOT TAKEN, reads {back}'}")
    m.close()
    print(f"{bad} not taken")
    return 1 if bad else 0


def save(got, port, path):
    with open(path, "x", encoding="utf-8", newline="\n") as f:
        f.write(f"# Pixhawk settings read over {port}, {time.strftime('%Y-%m-%d %H:%M')} (tools/px4_params.py)\n")
        for n in sorted(got):
            f.write(f"1\t1\t{n}\t{got[n][0]:.9g}\t{got[n][1]}\n")


def show(a, b, only_wanted):
    names = sorted(a) if only_wanted else sorted(set(a) | set(b))
    bad = [(n, a.get(n, (None,))[0], b.get(n, (None,))[0]) for n in names if n not in a or n not in b or not same(a[n][0], b[n][0])]
    for n, x, y in bad:
        print(f"  {n:18} {x!s:>22} {y!s:>22}")
    print(f"{len(bad)} of {len(names)} differ")
    return 1 if bad else 0


def main(a):
    if a[:1] == ["save"] and len(a) == 3:
        save(read_all(a[1]), a[1], a[2])
        return 0
    if a[:1] == ["compare"] and len(a) == 3:
        return show(load(a[2]), read_all(a[1]), True)
    if a[:1] == ["load"] and len(a) == 4:
        want, got = load(a[2]), read_all(a[1])
        save(got, a[1], a[3])
        return write(a[1], want, got)
    if a[:1] == ["diff"] and len(a) == 3:
        return show(load(a[1]), load(a[2]), False)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
