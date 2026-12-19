"""Several flights of a take-off set at once, each in a slot of its own (tools/sim_slot.sh; wiki problem S34). takeoff_set.sh calls this inside
its turn of the gazebo lane; by hand, in Git Bash or PowerShell on the PC:

    python -I tools/one_button/takeoff_slots.py OUT_DIR CASES.json [--slots auto|N] [--max N] [--detector auto|card|processor] [--try NAME=VALUE]

auto: four at first (two with --detector processor); one more after a round in which every flight was steady and the PC had room. --max counts every simulator on the PC, those of
other agents too (they fly in slots of their own names): no flight starts while so many are in the air, and a disturbed flight lowers that number
for the rest of the set to one under what was in the air beside it. The person finder runs on the graphics card for all flights (tools/sim_detector, one for each set) if the case's build knows how;
--detector processor: in each flight's own program, where more than two at once do not keep their picture rate. --try: a setting of the environment for every second slot, to compare under
the same load. Every flight is checked (steady.py: picture rate and waits; here also the simulator against the real clock); a disturbed one
goes to takeoff/disturbed/ and is flown again, up to 5 times. A case with a flight log is skipped, so the same command resumes. Cases that fly
the real Pi's program ("pi") need the network and the Pi to themselves: alone, without a slot, at the end. slots.csv beside the flights keeps
how many flew beside each, its picture rate and the simulator's speed."""
import csv
import glob
import json
import os
import shutil
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import steady  # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
WSL_REPO = "/mnt/g/DroneProject"
START, MAX, MAX_PROCESSOR, TRIES, GROW_BELOW, MIN_SPEED = 4, 6, 2, 5, 80.0, 0.97      # MAX, MAX_PROCESSOR: simulators on the PC, measured (S34)
lock = threading.Lock()


def say(*a):
    with lock:
        print(time.strftime("%H:%M:%S"), *a, flush=True)


def speed(d):
    """Seconds in the simulator for one on the real clock, while it followed"""
    f = glob.glob(d + "/run_*_vision.csv")
    if not f:
        return None
    with open(f[0], newline="") as h:
        p = [(float(r["stamp_s"]), float(r["rx_s"])) for r in csv.DictReader(h) if r.get("stamp_s") and r.get("rx_s")]
    return (p[-1][0] - p[0][0]) / (p[-1][1] - p[0][1]) if len(p) > 50 else None


def simulators():
    """how many are in the air on this PC, whoever started them"""
    r = subprocess.run(["wsl", "-d", "Ubuntu-24.04", "-u", "root", "--", "pgrep", "-fc", "^gz sim --verbose.* -s "], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
    try:
        return int(r.stdout.split()[-1])
    except (IndexError, ValueError):
        return 0


def inside(*cmd):
    return subprocess.run(["wsl", "-d", "Ubuntu-24.04", "--", *cmd], stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=60)


class Detector:
    """the person finder on the graphics card, for the flights of this set; it ends with it"""
    def __init__(self):
        self.process, self.socket = None, None

    def start(self):
        import socket
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        log = open(os.path.join(REPO, "sim", "flights", "sim_detector.log"), "a")
        self.process = subprocess.Popen([sys.executable, os.path.join(REPO, "tools", "sim_detector", "server.py"), str(port)], stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT)
        self.socket = f"/run/user/1000/sim_detector_{port}.sock"
        for _ in range(60):
            time.sleep(2)
            if self.process.poll() is not None:
                return False
            if "yes" in inside("python3", "-I", "-c", f"import socket; s = socket.socket(socket.AF_UNIX); s.connect('{self.socket}'); print('yes')").stdout and "ready on the graphics card" in open(log.name).read():
                return True
        return False

    def stop(self):
        if self.process:
            self.process.terminate()


class Set:
    def __init__(self, out, cases, slots, most=None, trial=None, detector="auto"):
        self.out, self.file = out, cases
        d = json.load(open(cases))
        self.cases = d.get("cases", d)
        left = [c for c in self.cases if not os.path.exists(f"{out}/{c}/flight.ulg")]
        self.queue = [c for c in left if not self.cases[c].get("pi")]
        self.alone = [c for c in left if self.cases[c].get("pi")]
        builds = {self.cases[c].get("build", "") for c in self.queue}
        knows = {b: "detector_server" in inside("grep", "-ao", "-m1", "detector_server", f"/home/user/build/{b}/shirt_node").stdout for b in builds} if detector != "processor" and self.queue else {}
        self.card = {c: knows.get(self.cases[c].get("build", ""), False) for c in self.queue}
        if detector == "card" and not all(self.card.values()):
            sys.exit("these builds have no detector_server: " + ", ".join(b for b in builds if not knows.get(b)))
        most = most or (MAX if self.queue and all(self.card.values()) else MAX_PROCESSOR)
        self.detector = Detector()
        self.auto, self.most, self.trial, self.total = slots == "auto", most, trial, 0
        self.want = min(START, self.most) if self.auto else int(slots)
        self.air, self.beside, self.tries, self.good, self.failed, self.load = {}, {}, {}, 0, [], []

    def rel(self, p):
        return WSL_REPO + "/" + os.path.relpath(p, REPO).replace("\\", "/")

    def fly(self, case, slot):
        cmd = ["wsl", "-d", "Ubuntu-24.04"]
        if slot is not None:
            cmd += ["-u", "root", "--", "bash", WSL_REPO + "/tools/sim_slot.sh", f"take{slot}"]
        else:
            cmd += ["--"]
        if slot is not None:
            cmd += ["env", *([self.trial] if self.trial and slot % 2 == 0 else []), *([f"SIM_DETECTOR={self.detector.socket}"] if self.card.get(case) else [])]
        cmd += ["timeout", "-k", "10", "420", "python3", "-P", WSL_REPO + "/tools/one_button/takeoff_case.py", self.rel(self.out), self.rel(self.file), case]
        os.makedirs(self.out, exist_ok=True)
        try:
            r = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=520)
            lines = [x for x in (r.stdout + r.stderr).splitlines() if x.startswith(case + " ") or "rror" in x or "slot" in x]
        except subprocess.TimeoutExpired:
            lines = ["no end after 520 s"]
        for x in lines[-2:]:
            say(x[:400])

    def one(self, case, slot):
        d = f"{self.out}/{case}"
        shutil.rmtree(d, ignore_errors=True)
        self.fly(case, slot)
        with lock:
            most = self.beside.pop(case, 1)
            self.tries[case] = self.tries.get(case, 0) + 1
        if not os.path.exists(d + "/result.json"):
            say(f"{case}: no result (try {self.tries[case]})")
            return self.again(case, 2)
        m, v = steady.times(d), speed(d)
        said = open(d + "/node.txt", errors="replace").read() if os.path.exists(d + "/node.txt") else ""
        where = "" if not said else "lost the card" if "detector server lost" in said else "card" if "on the graphics card" in said else "processor"
        bad = m is not None and (steady.disturbed(m) or (v is not None and v < MIN_SPEED))
        with lock:
            new = not os.path.exists(self.out + "/slots.csv")
            with open(self.out + "/slots.csv", "a", newline="") as f:
                w = csv.writer(f)
                if new:
                    w.writerow("time case try simulators_on_the_PC detector setting pictures_a_second longest_wait_s simulator_speed disturbed".split())
                w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), case, self.tries[case], most, where, self.trial if self.trial and slot is not None and slot % 2 == 0 else "", *([f"{m[0]:.2f}", f"{m[1]:.2f}"] if m else ["", ""]), f"{v:.3f}" if v else "", int(bad)])
        say(f"{case}: {most} simulators on the PC, person finder: {where or 'none'}" + (f", {self.trial}" if self.trial and slot is not None and slot % 2 == 0 else "") + ", " + (f"{m[0]:.1f} pictures a second, longest wait {m[1]:.2f} s, simulator at {v or 0:.3f} of real time" if m else "no follow to check") + (": DISTURBED: set aside, flown again" if bad else ": steady"))
        if bad:
            aside = os.path.join(steady.ROOT, "disturbed", f"{os.path.basename(self.out)}_{case}_{time.strftime('%m%d_%H%M%S')}")
            os.makedirs(os.path.dirname(aside), exist_ok=True)
            shutil.move(d, aside)
            with lock:
                self.good = 0
                if self.auto and 1 < most <= self.most:
                    self.most = most - 1
                    self.want = min(self.want, self.most)
                    print(f"         at most {self.most} simulators on the PC from here on", flush=True)
            return self.again(case, TRIES)
        with lock:
            self.good += 1
            room = not self.load or max(self.load[-6:]) < GROW_BELOW
            if self.auto and self.good >= self.want and self.want < self.most and room and len(self.queue) > 0:
                self.want, self.good = self.want + 1, 0
                print(f"         all steady: {self.want} at once from here on (PC load lately up to {max(self.load[-6:] or [0]):.0f}%)", flush=True)

    def again(self, case, most):
        with lock:
            if self.tries[case] < most:
                self.queue.insert(0, case)
            else:
                self.failed.append(case)

    def run(self):
        try:
            return self.all()
        finally:
            self.detector.stop()

    def all(self):
        stop = threading.Event()

        def watch():
            while not stop.is_set():
                self.load.append(steady.cpu(10))
                self.total = simulators()
                with lock:
                    for c in self.beside:
                        self.beside[c] = max(self.beside[c], self.total, len(self.air))
        threading.Thread(target=watch, daemon=True).start()
        if any(self.card.values()) and not self.detector.start():
            say("the person finder on the graphics card did not start (sim/flights/sim_detector.log): stopped; --detector processor flies without it")
            return 1
        self.total = simulators()
        if (self.queue or self.alone) and not self.total and steady.main(["wait", "240"]):   # nobody flies: anything that loads the PC is something else
            say("the PC was not quiet for a minute in 4 hours: stopped")
            return 1
        while self.queue or self.air:
            for c, t in list(self.air.items()):
                if not t[0].is_alive():
                    t[0].join()
                    del self.air[c]
            if self.queue and len(self.air) < self.want and max(self.total, len(self.air)) < self.most:
                used = {t[1] for t in self.air.values()}
                slot = next(i for i in range(1, 99) if i not in used)
                with lock:
                    case = self.queue.pop(0)
                    self.total = max(self.total, len(self.air)) + 1
                    self.beside[case] = self.total
                say(f"{case}: starts in slot {slot}; {self.total} simulators on the PC")
                t = threading.Thread(target=self.one, args=(case, slot))
                t.start()
                self.air[case] = (t, slot)
                time.sleep(12)          # the starts are the heaviest part: one after another
            time.sleep(1)
        stop.set()
        for case in self.alone:
            while not os.path.exists(f"{self.out}/{case}/flight.ulg") and self.tries.get(case, 0) < TRIES:
                steady.main(["wait", "240"])
                self.one(case, None)
        if self.failed:
            say("not flown:", *self.failed)
        return int(bool(self.failed))


if __name__ == "__main__":
    a = sys.argv[1:]
    opt = {k: a[a.index(k) + 1] for k in ("--slots", "--max", "--try", "--detector") if k in a}
    if len(a) < 2:
        sys.exit(__doc__)
    sys.exit(Set(os.path.abspath(a[0]).replace("\\", "/"), os.path.abspath(a[1]), opt.get("--slots", "auto"), int(opt["--max"]) if "--max" in opt else None, opt.get("--try"), opt.get("--detector", "auto")).run())
