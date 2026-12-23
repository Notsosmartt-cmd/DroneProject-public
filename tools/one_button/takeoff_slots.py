"""Several flights of a take-off set at once, each in a slot of its own (tools/sim_slot.sh; wiki problem S34). takeoff_set.sh calls this; by hand:

    python -I tools/one_button/takeoff_slots.py OUT_DIR CASES.json [OUT_DIR2 CASES2.json ...] [--max N] [--detector auto|card|processor] [--try NAME=VALUE]

Each flight asks tools/heavy_guard.py for a share of its own (--kind flight) and starts when it fits, so the sets of several agents fill the PC
together (wiki/AGENTS.md, "Sharing this PC"). Several sets: give them all to one call; they fly mixed and
share one person finder (2 to 3 GB each: five calls for five sets left room for three flights instead of four, 2026-12-19). --max: no more of these
at once, waiting ones included; a disturbed flight lowers it by one for the rest.
The person finder runs on the graphics card (tools/sim_detector, one for each call) if the case's build knows how; --detector processor: in each
flight's own program, where more than two at once do not keep their picture rate. --try: a setting of the environment for every second flight, to
compare under the same load. Every flight is checked (steady.py: picture rate and waits; here also the simulator against the real clock); a disturbed
one goes to takeoff/disturbed/ and is flown again, up to 5 times. A case with a flight log is skipped, so the same command resumes. Cases that fly
the real Pi's program ("pi") need the network and the Pi to themselves: without a slot, with no other flight, at the end, all in one turn of the guard's gazebo
lane (the sky has to be emptied for them once, not five times). slots.csv beside the
flights keeps how many simulators were in the air beside each, its picture rate and the simulator's speed."""
import csv
import glob
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import steady  # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
WSL_REPO = os.environ.get("DRONE_REPO", "/mnt/g/DroneProject")   # the repo as WSL sees it
MAX, TRIES, MIN_SPEED = 6, 5, 0.97      # MAX: the guard lets through what fits; this keeps the waiting line short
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
    def __init__(self, sets, most, trial=None, detector="auto", in_lane=False):
        self.sets, self.in_lane = sets, in_lane       # in_lane: called by itself, below, in the turn for the real Pi
        self.cases, self.of, rows = {}, {}, []        # a flight goes by SET/CASE
        for out, file in sets:
            d = json.load(open(file))
            rows.append([(f"{os.path.basename(out)}/{c}", v, out, file, c) for c, v in d.get("cases", d).items()])
        for row in itertools.zip_longest(*rows):      # the sets in turn
            for key, v, *rest in filter(None, row):
                self.cases[key], self.of[key] = v, rest
        left = [k for k, (out, _, c) in self.of.items() if not os.path.exists(f"{out}/{c}/flight.ulg")]
        self.queue = [c for c in left if not self.cases[c].get("pi")]
        self.alone = [c for c in left if self.cases[c].get("pi")]
        builds = {self.cases[c].get("build", "") for c in self.queue}
        knows = {b: "detector_server" in inside("grep", "-ao", "-m1", "detector_server", f"/home/user/build/{b}/shirt_node").stdout for b in builds} if detector != "processor" and self.queue else {}
        self.card = {c: knows.get(self.cases[c].get("build", ""), False) for c in self.queue}
        if detector == "card" and not all(self.card.values()):
            sys.exit("these builds have no detector_server: " + ", ".join(b for b in builds if not knows.get(b)))
        self.card |= {c: detector != "processor" for c in self.alone if in_lane}       # there the picture sender finds the people (frame_sender)
        # the drone's box shift (camera_box_shift, problem D20) corrects the chip's turned detector: the simulated detector must have that fault, and
        # one detector serves the whole call, so sets with and without the shift are not flown together
        shifted = {bool(self.cases[c].get("node", {}).get("camera_box_shift")) for c in self.queue + self.alone}
        if len(shifted) > 1:
            sys.exit("some cases have camera_box_shift and some do not: fly them in separate calls (one simulated detector serves a call)")
        if shifted == {True} and os.environ.get("SIM_DETECTOR_TURNED") != "1":
            os.environ["SIM_DETECTOR_TURNED"] = "1"
            say("camera_box_shift in the cases: the simulated detector has the chip's fault (SIM_DETECTOR_TURNED=1)")
        self.detector, self.most, self.trial, self.started = Detector(), most, trial, 0
        self.slow, self.setup = {}, False
        self.threads, self.flying, self.beside, self.tries, self.failed = {}, set(), {}, {}, []

    def rel(self, p):
        return WSL_REPO + "/" + os.path.relpath(p, REPO).replace("\\", "/")

    def fly(self, case, trial):
        """one flight, as a job of the guard; its clock runs from when the guard lets it start"""
        out, file, short = self.of[case]
        name = re.sub(r"[^A-Za-z0-9_-]", "_", case)
        pi = bool(self.cases[case].get("pi"))
        share = ["--kind", "flight" if self.card.get(case) else "flight_processor", "--for", "5"]
        cmd = [] if pi else [sys.executable, "-I", os.path.join(REPO, "tools", "heavy_guard.py"), "run", *share, name, "--"]
        cmd += ["wsl", "-d", "Ubuntu-24.04"]
        if not pi:
            cmd += ["-u", "root", "--", "bash", WSL_REPO + "/tools/sim_slot.sh", name, "env", *([trial] if trial else []), *([f"SIM_DETECTOR={self.detector.socket}"] if self.card.get(case) else [])]
        else:
            cmd += ["--", "env", *([f"SIM_DETECTOR={self.detector.socket}"] if self.card.get(case) else [])]
        cmd += ["timeout", "-k", "10", "420", "python3", "-P", WSL_REPO + "/tools/one_button/takeoff_case.py", self.rel(out), self.rel(file), short]
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        late = None
        if pi:
            say(f"{case}: in the air, with the real Pi")
            late = threading.Timer(520, p.kill)
            late.start()
        for x in p.stdout:
            if x.startswith("heavy_guard:") and " starts " in x:
                with lock:
                    self.flying.add(case)
                    self.beside[case] = len(self.flying)
                say(f"{case}: in the air")
                late = threading.Timer(520, p.kill)
                late.start()
            elif x.startswith(short + " ") or "rror" in x or x.startswith("slot "):
                say(x.rstrip()[:400])
        p.wait()
        if late:
            late.cancel()
        with lock:
            self.flying.discard(case)

    def one(self, case, trial=None):
        out, _, short = self.of[case]
        d = f"{out}/{short}"
        shutil.rmtree(d, ignore_errors=True)
        self.fly(case, trial)
        with lock:
            most = self.beside.pop(case, 1)
            self.tries[case] = self.tries.get(case, 0) + 1
        if not os.path.exists(d + "/result.json"):
            say(f"{case}: no result (try {self.tries[case]})")
            return self.again(case, 2)
        m, v = steady.times(d), speed(d)
        said = open(d + "/node.txt", errors="replace").read() if os.path.exists(d + "/node.txt") else ""
        if os.path.exists(d + "/sender.txt"):
            said += open(d + "/sender.txt", errors="replace").read()
        where = "" if not said else "lost the card" if "detector server lost" in said else "card" if "on the graphics card" in said else "processor"
        bad = m is not None and (steady.disturbed(m) or (v is not None and v < MIN_SPEED))
        with lock:
            new = not os.path.exists(out + "/slots.csv")
            with open(out + "/slots.csv", "a", newline="") as f:
                w = csv.writer(f)
                if new:
                    w.writerow("time case try simulators_on_the_PC detector setting pictures_a_second longest_wait_s simulator_speed disturbed".split())
                w.writerow([time.strftime("%Y-%m-%d %H:%M:%S"), short, self.tries[case], most, where, trial or "", *([f"{m[0]:.2f}", f"{m[1]:.2f}"] if m else ["", ""]), f"{v:.3f}" if v else "", int(bad)])
        say(f"{case}: {most} simulators on the PC, person finder: {where or 'none'}" + (f", {trial}" if trial else "") + ", "
            + (f"{m[0]:.1f} pictures a second, longest wait {m[1]:.2f} s, simulator at {v or 0:.3f} of real time" if m else "no follow to check") + (": DISTURBED: set aside, flown again" if bad else ": steady"))
        if bad:
            aside = os.path.join(steady.ROOT, "disturbed", f"{os.path.basename(out)}_{short}_{time.strftime('%m%d_%H%M%S')}")
            os.makedirs(os.path.dirname(aside), exist_ok=True)
            shutil.move(d, aside)
            with lock:
                if self.most > 1:
                    self.most = max(1, min(self.most, len(self.flying) + 1) - 1)
                    print(f"         at most {self.most} of these at once from here on", flush=True)
            if not steady.disturbed(m):
                # only too slow, and by as much as the time before: that is how this is set up, and flying again changes nothing (low_pi1,
                # 2026-12-19: 25 good flights set aside in 73 minutes)
                was, self.slow[case] = self.slow.get(case), v
                if was and abs(was - v) < 0.03:
                    self.setup = True
                    say(f"{case}: {was:.3f} and {v:.3f} of real time: not a disturbance but the setup. Not flown again; mend the cause. The flights are in disturbed/")
                    return self.again(case, 0)
            return self.again(case, TRIES)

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
        if any(self.card.values()) and not self.detector.start():
            say("the person finder on the graphics card did not start (sim/flights/sim_detector.log): stopped; --detector processor flies without it")
            return 1
        stop = threading.Event()

        def watch():
            while not stop.wait(15):
                if self.flying:
                    n = simulators()
                    with lock:
                        for c in self.beside:
                            self.beside[c] = max(self.beside[c], n, len(self.flying))
        threading.Thread(target=watch, daemon=True).start()
        while self.queue or self.threads:
            self.threads = {c: t for c, t in self.threads.items() if t.is_alive()}
            with lock:
                case = self.queue.pop(0) if self.queue and len(self.threads) < self.most else None
            if case:
                self.started += 1
                t = self.threads[case] = threading.Thread(target=self.one, args=(case, self.trial if self.started % 2 == 0 else None))
                t.start()
                time.sleep(8)          # the starts are the heaviest part: one after another
            time.sleep(1)
        stop.set()
        if self.alone and not self.in_lane:
            n = len(self.alone)
            return subprocess.call([sys.executable, "-I", os.path.join(REPO, "tools", "heavy_guard.py"), "run", "--lane", "gazebo", "--for", str(5 * n), "_".join(sorted({c.split("/")[0] for c in self.alone})) + "_the_real_Pi", "--",
                                    sys.executable, "-I", os.path.abspath(__file__), *itertools.chain(*self.sets), "--in-lane"]) or int(bool(self.failed))
        for case in self.alone:
            if self.setup:
                self.failed.append(case)
                continue
            while not self.setup and not os.path.exists("{0}/{2}/flight.ulg".format(*self.of[case])) and self.tries.get(case, 0) < TRIES:
                self.one(case)
        if self.failed:
            say("not flown:", *self.failed)
        return int(bool(self.failed))


if __name__ == "__main__":
    a, opt, sets = sys.argv[1:], {}, []
    while a:
        x = a.pop(0)
        if x == "--in-lane":
            opt[x] = True
        elif x in ("--max", "--try", "--detector"):
            opt[x] = a.pop(0)
        elif not x.startswith("--") and a and a[0].endswith(".json"):
            sets.append((os.path.abspath(x).replace("\\", "/"), os.path.abspath(a.pop(0)).replace("\\", "/")))
        else:
            sys.exit(__doc__)
    if not sets:
        sys.exit(__doc__)
    sys.exit(Set(sets, int(opt.get("--max", MAX)), opt.get("--try"), opt.get("--detector", "auto"), "--in-lane" in opt).run())
