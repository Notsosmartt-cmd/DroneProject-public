"""Is the drone in the state it last flew well in? Compares it with data/known-good-DATE/ and says READY or what differs (wiki finding 272). Writes nothing.

On the PC, the Pi on its Ethernet cable and the drone powered:   python tools/pi_bench/known_good.py [FOLDER]
Checks the Pixhawk's settings (what it counts and calibrates by itself is left out), stored fences, the Pi's program, models and service, free space,
power flags and the battery. It cannot see the propellers, the radio's card or the place: those are asked for at the end.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
G = Path(sys.argv[1]) if len(sys.argv) > 1 else sorted((ROOT / "data").glob("known-good-*"))[-1]
SSH = ["-i", str(Path.home() / ".ssh/drone_pi"), "-o", "BatchMode=yes", "-o", "ConnectTimeout=8"]
PI = "drone@192.168.50.2"
OWN = re.compile(r"^(LND_FLIGHT_T|COM_FLIGHT_UUID|CAL_.*(OFF|SCALE|PRIO|TEMP|ID|ROT)|SENS_(BARO|GPS|DPRES)|EKF2_MAG_DECL|MPC_THR_HOVER$|STAT_|SYS_(AUTOCONFIG|CAL_)|MC_AT_APPLY)")


def load(p):
    return {f[2]: float(f[3]) for f in (x.split("#")[0].split() for x in p.read_text(encoding="utf-8").splitlines()) if len(f) == 5}


def run(*a):
    return subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace")


if run("ssh", *SSH, PI, "true").returncode:
    sys.exit("The Pi does not answer: cable in, drone powered, wait a minute.")
run("scp", "-q", *SSH, str(ROOT / "tools/px4_params.py"), str(G / "pi.sha256"), PI + ":/tmp/")
r = run("ssh", *SSH, PI, r"""cd ~; echo "@@sums"; sha256sum -c --quiet /tmp/pi.sha256 2>&1; echo "@@state"; systemctl is-enabled shirt-node; vcgencmd get_throttled; df --output=avail -BG / | tail -1
trap 'sudo systemctl start shirt-node' EXIT; sudo systemctl stop shirt-node; rm -f /tmp/now.params; echo "@@params"; timeout 120 ~/venvs/mavproxy/bin/python /tmp/px4_params.py save /dev/serial0 /tmp/now.params | tail -1
echo "@@pixhawk"; timeout 60 ~/venvs/mavproxy/bin/python - <<'EOP'
import time
from pymavlink import mavutil
m = mavutil.mavlink_connection("/dev/serial0", baud=921600, source_system=255, source_component=190, dialect="common"); m.wait_heartbeat(timeout=20)
v = None; e = time.time() + 8
while time.time() < e and not v:
    x = m.recv_match(type="SYS_STATUS", blocking=True, timeout=1); v = x and x.voltage_battery / 1000
print("volts", v)
for n, t in (("mission", 0), ("fence", 1)):
    c = None
    for _ in range(4):
        m.mav.mission_request_list_send(1, 1, t); x = m.recv_match(type="MISSION_COUNT", blocking=True, timeout=1.5)
        if x and getattr(x, "mission_type", 0) == t: c = x.count; break
    m.mav.mission_ack_send(1, 1, 0, t); print(n, c)
EOP""")
part = {k: v.strip() for k, v in re.findall(r"@@(\w+)\n(.*?)(?=@@|\Z)", r.stdout, re.S)}
bad, note = [], []
if part.get("sums") != "":
    bad.append("the Pi's program or models differ: " + part.get("sums", "not read")[:300])
st = part.get("state", "").split()
if len(st) < 3 or st[0] != "enabled":
    bad.append("the Pi's program does not start by itself")
if "throttled=0x0" not in st:
    bad.append("the Pi reports weak power: " + " ".join(st))
elif int(re.sub(r"\D", "", st[-1])) < 3:
    bad.append(f"only {st[-1]} free on the Pi's card")
now = ROOT / "data/.now.params"
now.unlink(missing_ok=True)
run("scp", "-q", *SSH, PI + ":/tmp/now.params", str(now))
if not now.exists():
    bad.append("the Pixhawk's settings were not read: " + part.get("params", ""))
else:
    a, b = load(G / "pixhawk.params"), load(now)
    now.unlink()
    for k in sorted(set(a) | set(b)):
        if not OWN.match(k) and abs(a.get(k, 1e99) - b.get(k, -1e99)) > 1e-5 * max(1, abs(a.get(k, 0))):
            bad.append(f"Pixhawk {k}: was {a.get(k)}, now {b.get(k)}")
    print(f"Pixhawk: {len(b)} settings read")
px = dict(x.split(" ", 1) for x in part.get("pixhawk", "").splitlines() if " " in x)
if px.get("fence") != "0" or px.get("mission") != "0":
    bad.append(f"stored on the Pixhawk: mission {px.get('mission')}, fence {px.get('fence')} (a fence of another place refuses the take-off)")
try:
    if float(px.get("volts")) < 12.2:
        note.append(f"battery {px['volts']} V: charge it (full is about 12.6)")
except (TypeError, ValueError):
    note.append("battery voltage not read")
for x in bad:
    print("DIFFERENT  ", x)
for x in note:
    print("NOTE       ", x)
print("\nREADY: as in " + G.name if not bad else "\nNOT AS IN " + G.name)
print("Not seen from here: all four propellers grip when the bell is held, no cracks, radio on TAKEOFF1, flat hard ground.")
sys.exit(bool(bad))
