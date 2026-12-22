"""One-button take-off in the simulator, with the pilot's radio switches as PX4 reads them (no mode or arm commands).

In WSL, through the gazebo lane (tools/one_button/run.sh):   python3 -I tools/one_button/one_button_test.py OUT SCENARIO

The radio is RC_CHANNELS_OVERRIDE at 50 Hz on PX4's ground-station port: PX4 takes it as receiver channels, so its own
switch, arming and radio-loss code runs. Channels as on the real drone (read back from it 2026-12-11): 1 roll, 2 pitch,
3 throttle, 4 yaw, 5 SA = kill, 6 = SB flight mode (Stabilized / Altitude / Position). Added here, proposed: mode slot
2 = Takeoff, 3 = Hold; 7 = arm, pressed by the same switch as slot 2 ("GO"); 8 = Follow (Offboard). The real drone's radio-loss,
companion-loss and speed settings are used. The throttle stick rests at the bottom, as a pilot's does at take-off.

Two ways to wire GO in the radio. First (plain names): the mode channel stays on Takeoff while GO is on. That climbs 2 m
more each time Follow is switched off (2026-12-12). Second (names with b_): GO is a button; the radio holds the mode
channel on Takeoff for 20 s after the press, then on Hold, so Follow off leaves the drone where it is.

Each scenario starts its own simulator, and PX4's saved parameters are put back afterwards. Written to OUT/SCENARIO:
events.csv (mode, armed, the switches), messages.txt, the flight log; result.json from the log's true position.
"""
import csv
import glob
import json
import math
import os
import shutil
import socket
import struct
import subprocess
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ready import Ready  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HOME = os.path.expanduser("~")
BUILD = os.environ.get("PX4_DIR", HOME + "/PX4-Autopilot") + "/build/px4_sitl_default"
ROOT = BUILD + "/rootfs"
NODE = os.environ.get("BUILD", HOME + "/build/shirt_node_places10") + "/shirt_node"
REAL = {"COM_RCL_EXCEPT": 0, "NAV_RCL_ACT": 3, "COM_RC_LOSS_T": 0.5, "COM_FAIL_ACT_T": 5, "NAV_DLL_ACT": 0, "COM_OBL_RC_ACT": 5,
        "COM_OF_LOSS_T": 1, "COM_POS_LOW_ACT": 3, "GF_ACTION": 2, "GF_MAX_HOR_DIST": 40, "GF_MAX_VER_DIST": 20, "MPC_XY_VEL_MAX": 3,
        "COM_ARM_WO_GPS": 1, "COM_DISARM_PRFLT": 10, "COM_DISARM_LAND": 2, "MAN_OVERRIDE_SPD": 1, "COM_RC_IN_MODE": 3,
        "RC_CHAN_CNT": 8, "RC_MAP_ROLL": 1, "RC_MAP_PITCH": 2, "RC_MAP_THROTTLE": 3, "RC_MAP_YAW": 4, "RC_MAP_KILL_SW": 5, "RC_MAP_FLTMODE": 6,
        "COM_FLTMODE1": 8, "COM_FLTMODE4": 1, "COM_FLTMODE6": 2}
ADDED = {"COM_FLTMODE2": 10, "COM_FLTMODE3": 4, "RC_MAP_ARM_SW": 7, "RC_MAP_OFFB_SW": 8, "MIS_TAKEOFF_ALT": 2.0}
SLOT = {"stab": 1083, "takeoff": 1250, "hold": 1417, "alt": 1750 - 167, "land": 1750, "pos": 1917}
MODES = {(1, 0): "Manual", (2, 0): "Altitude", (3, 0): "Position", (4, 2): "Takeoff", (4, 3): "Hold", (4, 4): "Mission", (4, 5): "Return",
         (4, 6): "Land", (5, 0): "Acro", (6, 0): "Offboard", (7, 0): "Stabilized"}


def crc(data, extra):
    c = 0xFFFF
    for b in data + bytes([extra]):
        t = b ^ (c & 0xFF)
        t = (t ^ (t << 4)) & 0xFF
        c = ((c >> 8) ^ (t << 8) ^ (t << 3) ^ (t >> 4)) & 0xFFFF
    return c


class Radio:
    """The pilot's radio and an ear on PX4's messages."""

    def __init__(self, out):
        self.s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.s.bind(("127.0.0.1", 0))
        self.s.settimeout(0.2)
        self.seq, self.on, self.stop = 0, False, False
        self.ch = [1500, 1500, 1000, 1500, 1000, SLOT["pos"], 1000, 1000]
        self.mode, self.armed, self.z, self.vz = "?", False, 0.0, 0.0
        self.pos, self.att, self.boot_s = None, None, None
        self.msgs, self.t0, self.lock = [], time.time(), threading.Lock()
        self.f = open(out + "/events.csv", "w", newline="")
        self.w = csv.writer(self.f)
        self.w.writerow(["t_s", "what", "mode", "armed", "height_est_m"])
        self.mf = open(out + "/messages.txt", "w")
        for f in (self.send, self.listen):
            threading.Thread(target=f, daemon=True).start()

    def t(self):
        return time.time() - self.t0

    def pack(self, mid, extra, payload):
        with self.lock:
            self.seq = (self.seq + 1) & 255
            h = bytes([len(payload), 0, 0, self.seq, 255, 190]) + mid.to_bytes(3, "little") + payload
            self.s.sendto(b"\xfd" + h + struct.pack("<H", crc(h, extra)), ("127.0.0.1", 18570))

    def send(self):
        n = 0
        while not self.stop:
            if n % 50 == 0:
                self.pack(0, 50, struct.pack("<IBBBBB", 0, 6, 8, 0, 4, 3))       # a ground station's heartbeat
            if self.on:
                self.pack(70, 124, struct.pack("<8H2B", *self.ch, 1, 1) + struct.pack("<10H", *[0] * 10))
            n += 1
            time.sleep(0.02)

    def note(self, what):
        self.w.writerow([f"{self.t():.2f}", what, self.mode, int(self.armed), f"{-self.z:.2f}"])
        self.f.flush()
        print(f"{self.t():7.1f} {what:44s} {self.mode:10s} {'armed' if self.armed else '-':6s} {-self.z:5.2f} m", flush=True)

    def listen(self):
        while not self.stop:
            try:
                d = self.s.recv(4096)
            except socket.timeout:
                continue
            i = 0
            while i + 12 <= len(d) and d[i] == 0xFD:
                n = d[i + 1]
                mid, p, sysid, comp = int.from_bytes(d[i + 7:i + 10], "little"), d[i + 10:i + 10 + n], d[i + 5], d[i + 6]
                i += 12 + n + (13 if d[i + 2] & 1 else 0)
                if sysid != 1 or comp != 1:
                    continue
                if mid == 0:
                    p = p.ljust(9, b"\0")
                    cm, base = int.from_bytes(p[:4], "little"), p[6]
                    m, a = MODES.get(((cm >> 16) & 255, cm >> 24), f"{cm:08x}"), bool(base & 128)
                    if (m, a) != (self.mode, self.armed):
                        self.mode, self.armed = m, a
                        self.note("PX4: " + m + (" armed" if a else " disarmed"))
                elif mid == 32:
                    p = p.ljust(28, b"\0")
                    _ms, n_, e_, d_, vn, ve, vd = struct.unpack("<I6f", p[:28])
                    self.z, self.vz, self.pos = d_, vd, (time.time(), n_, e_, -d_, vn, ve, -vd)
                    self.boot_s = _ms / 1000.0          # PX4's clock, the simulator's in lockstep
                elif mid == 30:
                    _ms, roll, pitch = struct.unpack("<I2f", p.ljust(28, b"\0")[:12])
                    self.att = (time.time(), roll, pitch)
                elif mid == 253:
                    txt = p[1:51].split(b"\0")[0].decode(errors="replace").strip()
                    self.msgs.append((self.t(), txt))
                    self.mf.write(f"{self.t():.2f} {txt}\n")
                    self.mf.flush()

    # what the pilot does
    def set(self, what, **ch):
        for k, v in ch.items():
            self.ch[int(k[1:]) - 1] = v
        self.note("pilot: " + what)

    def stick(self, what, n, to, secs):
        a, t = self.ch[n - 1], time.time()
        self.note("pilot: " + what)
        while time.time() - t < secs:
            self.ch[n - 1] = int(a + (to - a) * (time.time() - t) / secs)
            time.sleep(0.01)
        self.ch[n - 1] = to

    def wait(self, cond, secs):
        t = time.time()
        while time.time() - t < secs:
            if cond():
                return True
            time.sleep(0.05)
        return False


def px(*a):
    return subprocess.run([f"{BUILD}/bin/px4-{a[0]}", *map(str, a[1:])], capture_output=True, text=True, timeout=20).stdout


class RadioLogic:
    """The proposed logic inside the pilot's radio (scenarios c_): what the switches make of channels 5 to 8.

    GO is a button. A press counts only with the throttle at the bottom, SB on Position and Follow off, and only once: the
    latch it sets is let go when SB is moved off Position. Latched, the mode channel is Takeoff for 20 s, then Hold, and the
    arm channel is up for the same 20 s. Not latched, the mode channel is SB's. PX4 reads the arm channel as a plain switch
    (COM_ARM_SWISBTN 0, the real drone's value): only a change arms, so nothing happens if it is up when the link starts;
    with 1 the drone armed and took off by itself then (boot_on, 3 of 3)."""

    early = False       # the second radio file (make_model.py --early): Follow may begin 6 s after the press, see run()
    land = False        # SC down (2026-12-17): Land over every mode and Follow off; the arm channel as it was (make_model.py)

    def __init__(self, r):
        self.r, self.sb, self.follow, self.t_go, self.t_join = r, "pos", False, None, None
        threading.Thread(target=self.run, daemon=True).start()

    def go(self, what="GO pressed"):
        ok = self.t_go is None and self.r.ch[2] < 1100 and self.sb == "pos" and not self.follow
        if ok:
            self.t_go = time.time()
        self.r.note("pilot: " + what + ("" if ok else " (the radio ignores it)"))

    def move(self, sb):
        self.sb = sb
        if sb != "pos":
            self.t_go = self.t_join = None
        self.r.note("pilot: SB to " + sb)

    def set_follow(self, on):
        self.follow = on
        self.r.note("pilot: Follow " + ("on" if on else "off"))

    def run(self):
        while not self.r.stop:
            s = None if self.t_go is None else time.time() - self.t_go
            # early: Follow asked for ends the take-off phase at once: Hold for half a second, then Follow, so that no new mode choice
            # comes after it. The arm channel stays up its full 20 s: let go in the climb PX4 could stop the motors.
            if self.early and self.follow and s is not None and s >= 6 and self.t_join is None:
                self.t_join = time.time()
            joined = None if self.t_join is None else time.time() - self.t_join
            self.r.ch[5] = SLOT[self.sb] if s is None else SLOT["takeoff"] if s < 20 and joined is None else SLOT["hold"]
            self.r.ch[6] = 2000 if s is not None and 0.2 < s < 20 else 1000
            # Follow waits for the 20 s to be over: the mode channel going from Takeoff to Hold is a new mode choice to PX4 and
            # ended a Follow switched on before it (found 2026-12-16, round of the hand-over)
            self.r.ch[7] = 2000 if self.follow and (s is None or s > 20.5 or (joined is not None and joined > 0.5)) else 1000
            if self.land:
                self.r.ch[5], self.r.ch[7] = SLOT["land"], 1000
            time.sleep(0.01)


WIRING_B = False


def go(r, button, lead=0.0):
    """One press of GO: the flight-mode channel goes to Takeoff and the arm channel up, at once or lead s later."""
    r.set("GO (Takeoff and arm on one switch)", c6=SLOT["takeoff"], **({} if lead else {"c7": 2000}))
    if lead:
        time.sleep(lead)
        r.set("GO: the arm channel follows", c7=2000)
    if button:                                  # the arm channel as a press that ends by itself
        time.sleep(1.5)
        r.set("GO: the arm press ends", c7=1000)
    if WIRING_B:
        def rest():
            time.sleep(18.5)
            if r.ch[5] == SLOT["takeoff"]:
                r.set("radio: 20 s are over, mode channel on Hold", c6=SLOT["hold"])
        threading.Thread(target=rest, daemon=True).start()


def hovering(r, secs=35):
    """Waits for a real hover (ready.py), not PX4's Hold; a flight that does not get there ends here."""
    c = Ready(ADDED["MIS_TAKEOFF_ALT"])
    ok = r.wait(lambda: c.update(time.time(), r.mode, r.armed, r.pos, r.att), secs)
    r.note("test: hovering" if ok else "test: NO HOVER: " + c.why)
    if not ok:
        raise RuntimeError("no steady hover: " + c.why)


def fly_up(r, button=True):
    go(r, button)
    hovering(r)


def land(r):
    """As a pilot: Position, throttle held down until the motors stop."""
    r.set("GO off, SB Position, throttle down", c6=SLOT["pos"], c7=1000, c3=1000)
    r.wait(lambda: not r.armed, 40)


def main():
    global WIRING_B
    out, name = sys.argv[1] + "/" + sys.argv[2], sys.argv[2]
    kind = name.rsplit("_", 1)[0] if name.rsplit("_", 1)[-1].isdigit() else name
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    # PX4 keeps parameters between starts: a flight without GPS before this one would leave its fusion off (it did, 2026-12-12)
    env = dict(os.environ, GZ_PARTITION="px4sim", PX4_PARAM_EKF2_GPS_CTRL="7", PX4_PARAM_EKF2_EV_CTRL="0", PX4_PARAM_EKF2_EV_DELAY="0",
               PX4_PARAM_EKF2_MAG_TYPE="0", PX4_PARAM_SIM_GPS_USED="10")
    subprocess.run(["bash", REPO + "/sim/gazebo/stop_sim.sh"], capture_output=True)
    saved = {f: open(f, "rb").read() for f in glob.glob(ROOT + "/parameters*.bson")}
    kind = "follow_c_full" if kind == "c_full" else kind
    WIRING_B, kind = kind.startswith("b_"), kind.removeprefix("b_")
    follow = kind.startswith("follow")
    world = "shirt_follow_mpfb"
    sim = subprocess.Popen(["bash", REPO + "/sim/gazebo/run_sim.sh", "--world", world, "--headless", "--no-qgc"],
                           stdout=open(out + "/sim.log", "w"), stderr=subprocess.STDOUT, env=env, start_new_session=True)
    node, r, res = None, None, {"scenario": name}
    try:
        log = lambda: open(out + "/sim.log", errors="replace").read()  # noqa: E731
        for _ in range(90):
            if "Startup script returned successfully" in log() and "home set" in log():
                break
            time.sleep(1)
        else:
            raise RuntimeError("PX4 not ready")
        button = "switch" not in kind and "c_full" not in kind                      # a press that ends by itself, unless the plain switch is tested
        for k, v in {**REAL, **ADDED, "COM_ARM_SWISBTN": int(button)}.items():
            px("param", "set", k, v)
        if kind == "nogps":
            px("param", "set", "SIM_GPS_USED", 0)
            time.sleep(15)
        time.sleep(5)
        r = Radio(out)
        if kind in ("boot_on", "boot_on_switch"):          # GO already on when the radio link starts
            r.ch[5], r.ch[6] = SLOT["takeoff"], 2000
        if kind == "boot_rest":                            # the button wiring at rest: mode channel on Hold, no arm press
            r.ch[5] = SLOT["hold"]
        r.on = True
        r.note("test: radio on")
        time.sleep(6)
        if follow:
            node = subprocess.Popen([NODE, REPO + "/node/config/sim.conf", "source=vision", "component=groundstation", "world=" + world,
                                     "forward_enabled=true", "auto_takeoff=false", "start_offboard=false", "start_at_home=false", "standby=true",
                                     "camera_fx=979.89", "camera_pitch_deg=-25", "image_width=1280", "image_height=960", "hold_alt_m=2",
                                     "follow_standoff_m=2.5", "person_height_m=1.72", "run_s=0", "log_dir=" + out],
                                    stdout=open(out + "/node.txt", "w"), stderr=subprocess.STDOUT, env=env)
            if not r.wait(lambda: "waiting for the pilot" in open(out + "/node.txt", errors="replace").read(), 60):
                raise RuntimeError("the node did not get ready")
            time.sleep(3)

        def locked():
            f = glob.glob(out + "/*_vision.csv")
            if not f:
                return False
            rows = open(f[0], errors="replace").read().splitlines()
            if len(rows) < 12:
                return False
            h = rows[0].split(",")
            try:
                return all(x.split(",")[h.index("locked_seen")] == "1" for x in rows[-9:-1])
            except (IndexError, ValueError):
                return False

        def engage():
            if not r.wait(locked, 150):
                raise RuntimeError("no lock in 150 s: Follow not asked for")
            r.note("test: person locked")
            r.set("Follow on", c8=2000)
            ok = r.wait(lambda: r.mode == "Offboard", 5)
            r.note("test: following" if ok else "test: Follow NOT taken")
            return ok

        if kind in ("boot_on", "boot_on_switch", "boot_rest"):
            time.sleep(20)
        elif kind == "relink":                             # GO left on, the link lost and back, on the ground
            r.on = False
            r.note("test: radio off")
            time.sleep(5)
            r.ch[5], r.ch[6] = SLOT["takeoff"], 2000
            r.on = True
            r.note("test: radio back, GO is on")
            time.sleep(20)
        elif kind == "nogps":
            fly_up(r)                                      # must end here with "no steady hover"
        elif kind == "follow_c_full":                      # every way out and every wrong press, with the radio's logic
            c = RadioLogic(r)
            time.sleep(1)
            c.go()
            hovering(r)
            time.sleep(8)
            c.go("GO again in the hover")
            time.sleep(8)
            if not r.wait(locked, 150):
                raise RuntimeError("no lock in 150 s: Follow not asked for")
            r.note("test: person locked")
            for _ in range(2):
                c.set_follow(True)
                time.sleep(12)
                c.go("GO while following")
                time.sleep(2)
                c.set_follow(False)
                time.sleep(6)
                c.go("GO after following")
                time.sleep(6)
            r.stick("throttle to the middle, quickly", 3, 1500, 0.3)
            time.sleep(4)
            c.go("GO in Position, throttle in the middle")
            time.sleep(4)
            c.move("alt")
            time.sleep(1)
            c.move("pos")
            time.sleep(4)
            c.go("GO in Position, latch free, throttle in the middle")
            time.sleep(5)
            r.stick("throttle down to land", 3, 1000, 1)
            r.note("test: landed" if r.wait(lambda: not r.armed, 40) else "test: NOT LANDED")
            time.sleep(6)
            c.go("GO for a second flight")
            hovering(r)
            time.sleep(8)
            c.move("alt")
            r.wait(lambda: not r.armed, 40)
        elif kind == "normal":
            fly_up(r)
            time.sleep(25)
            land(r)
        elif kind == "sameswitch":                         # the arm channel as a plain switch, up as long as GO is
            go(r, False)
            r.wait(lambda: r.mode == "Hold", 25)
            time.sleep(8)
            land(r)
        elif kind in ("stab_switch", "stab_button"):       # GO off with SB left on Stabilized: is the drone disarmed in the air?
            r.set("SB Stabilized", c6=SLOT["stab"])
            time.sleep(2)
            go(r, button)
            r.wait(lambda: r.mode == "Hold", 25)
            time.sleep(5)
            r.stick("throttle to the middle, slowly", 3, 1500, 4)
            time.sleep(1)
            r.set("GO off, SB is on Stabilized", c6=SLOT["stab"], c7=1000)
            time.sleep(8)
        elif kind == "stick":                              # the throttle moved to the middle in the hover
            fly_up(r)
            time.sleep(6)
            r.stick("throttle to the middle, quickly", 3, 1500, 0.3)
            time.sleep(15)
            land(r)
        elif kind == "sticks_climb":                       # and during the climb
            go(r, True)
            time.sleep(0.5)
            r.stick("roll stick pushed, climbing", 1, 1900, 0.2)
            time.sleep(1)
            r.stick("and let go", 1, 1500, 0.2)
            time.sleep(10)
            land(r)
        elif kind == "again":                              # GO pressed again in the hover: off and straight back on
            fly_up(r)
            time.sleep(6)
            r.set("GO off (SB Position, throttle at the bottom)", c6=SLOT["pos"], c7=1000)
            time.sleep(0.5)
            go(r, True)
            time.sleep(15)
            land(r)
        elif kind == "press_twice":                        # the button pressed again in the hover, nothing else touched
            fly_up(r)
            time.sleep(14)
            go(r, True)
            time.sleep(22)
            land(r)
        elif kind == "kill":
            go(r, True)
            r.wait(lambda: -r.z > 1.3, 20)
            r.set("KILL (SA)", c5=2000)
            time.sleep(8)
        elif kind in ("radio_climb", "radio_hover"):
            if kind == "radio_climb":
                go(r, True)
                r.wait(lambda: -r.z > 1.0, 20)
            else:
                fly_up(r)
                time.sleep(6)
            r.on = False
            r.note("test: RADIO LOST")
            time.sleep(40)
        elif kind == "gps_hover":
            fly_up(r)
            time.sleep(6)
            px("param", "set", "SIM_GPS_USED", 0)
            r.note("test: GPS LOST")
            time.sleep(40)
        elif follow:
            fly_up(r)
            engage()
            time.sleep(30)
            if kind == "follow_off":                       # Follow off with GO still on
                r.set("Follow off, GO still on", c8=1000)
                time.sleep(15)
                r.set("Follow on again", c8=2000)
                time.sleep(10)
                r.set("Follow off again, GO still on", c8=1000)
                time.sleep(12)
            elif kind == "follow_pi":
                node.kill()
                r.note("test: PI STOPPED")
                time.sleep(25)
            elif kind == "follow_radio":
                r.on = False
                r.note("test: RADIO LOST")
                time.sleep(40)
            elif kind == "follow_stick":
                r.stick("throttle to the middle, quickly", 3, 1500, 0.3)
                time.sleep(12)
            elif kind == "follow_pos":                     # the planned way out: throttle to the middle first (slowly), then SB
                r.stick("throttle to the middle, slowly", 3, 1500, 4)
                r.set("GO off, SB Position", c6=SLOT["pos"], c7=1000)
                time.sleep(1)
                r.set("Follow off", c8=1000)
                time.sleep(10)
            if r.on:
                r.set("Follow off", c8=1000)
                land(r)
        else:
            raise RuntimeError("no such scenario")
        r.note("test: end")
        res["ended"] = "ok"
    except Exception as e:  # noqa: BLE001
        res["ended"] = f"error: {e}"
        print(res["ended"], flush=True)
    finally:
        if node:
            node.kill()
        if r:
            r.stop = True
        subprocess.run(["bash", REPO + "/sim/gazebo/stop_sim.sh"], capture_output=True)
        try:
            sim.wait(timeout=30)
        except subprocess.TimeoutExpired:
            sim.kill()
        for f, b in saved.items():
            open(f, "wb").write(b)
        logs = sorted(glob.glob(ROOT + "/log/*/*.ulg"), key=os.path.getmtime)
        if logs and r and os.path.getmtime(logs[-1]) > r.t0:
            shutil.copy(logs[-1], out + "/flight.ulg")
        json.dump(res, open(out + "/result.json", "w"), indent=1)
    print("saved", out, flush=True)


if __name__ == "__main__":
    main()
