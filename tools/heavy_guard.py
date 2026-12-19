"""Heavy jobs of every agent on this PC, side by side as far as it carries them (problem P9; rules: wiki/AGENTS.md, "Sharing this PC").

    python -I tools/heavy_guard.py run --kind KIND [--threads N] [--gb N] [--vram N] [--for MINUTES] NAME -- COMMAND [ARGS ...]
    python -I tools/heavy_guard.py run --alone NAME -- COMMAND ...        a measurement: waits for every job to end and lets none start
    python -I tools/heavy_guard.py run --lane gazebo|rtx [--also ...] [--min-free-gb N] NAME -- COMMAND ...        the older form, see below
    python -I tools/heavy_guard.py status                                 who runs, who waits and why, what still fits, the latest notes
    python -I tools/heavy_guard.py say "TEXT" [--to WHO]                  leave a note for the other agents
    python -I tools/heavy_guard.py board [HOURS]                          read the notes (default: the last 12 hours)
    python -I tools/heavy_guard.py test                                   checks itself in a folder of its own, seconds, touches no job

A job starts as soon as what it needs fits beside what runs. What a KIND needs and what the PC has: tools/pc_resources.json. Checked together:
  threads   the larger of what the running jobs asked for and what the PC is really doing, plus the new job's; a lower limit while anything
            flies, because a simulated flight goes by the real clock
  memory    free now, less what jobs started in the last two minutes have still to take, stays over the limit
  NVIDIA    the card's memory asked for by all jobs
Whose agent has fewer jobs running goes first, then who asked first: a long queue of one agent does not keep the other out. A job that fits may overtake one that does not fit yet, for 20 minutes; then it waits behind it. Each flight is a job of its own
(--kind flight, inside tools/sim_slot.sh), so the sets of two sessions fill the PC together; do not hold a share for a whole set.

--lane is for scripts that need a thing to themselves: gazebo, a simulator WITHOUT a slot (its stop_sim.sh ends every other one, so it flies
with no other flight), rtx, one training or render queue at a time. They take threads and memory like any other job.
WHO is the name other agents see: HEAVY_WHO in the environment, else the session's own number.
Older history (one slot, then two lanes of one job each, 2026-12-10 to 2026-12-18): problem S9, findings 91 and 107."""
import contextlib
import ctypes
import json
import msvcrt
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(os.environ.get("HEAVY_DIR") or Path(__file__).resolve().parents[1])
JOBS, BOARD = ROOT / ".heavy_jobs", ROOT / ".heavy_jobs" / "board.jsonl"
R = json.loads((Path(__file__).resolve().parent / "pc_resources.json").read_text(encoding="utf-8"))
LANES = {"gazebo": "flight", "rtx": "training"}
OVERTAKE_S, SETTLE_S = 20 * 60, 120
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.OpenProcess.restype = k32.CreateJobObjectW.restype = k32.GetCurrentProcess.restype = ctypes.c_void_p
for f in ("GetExitCodeProcess", "GetProcessTimes", "CloseHandle"):
    getattr(k32, f).argtypes = {"GetExitCodeProcess": [ctypes.c_void_p] * 2, "GetProcessTimes": [ctypes.c_void_p] * 5, "CloseHandle": [ctypes.c_void_p]}[f]
k32.SetInformationJobObject.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32]
k32.AssignProcessToJobObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]


def end_children_with_me():
    """Put this process and everything it starts into a Windows job that ends with it: a guard that was killed left its job
    running while the lane looked free, and two trainings wrote the same models (2026-12-16 00:18)."""
    class Basic(ctypes.Structure):
        _fields_ = [("t1", ctypes.c_int64), ("t2", ctypes.c_int64), ("flags", ctypes.c_uint32), ("w1", ctypes.c_size_t), ("w2", ctypes.c_size_t),
                    ("n", ctypes.c_uint32), ("aff", ctypes.c_size_t), ("prio", ctypes.c_uint32), ("sched", ctypes.c_uint32)]

    class Ext(ctypes.Structure):
        _fields_ = [("basic", Basic), ("io", ctypes.c_uint64 * 6), ("m", ctypes.c_size_t * 4)]
    job, e = k32.CreateJobObjectW(None, None), Ext()
    e.basic.flags = 0x2000                                            # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if not (job and k32.SetInformationJobObject(job, 9, ctypes.byref(e), ctypes.sizeof(e)) and k32.AssignProcessToJobObject(job, k32.GetCurrentProcess())):
        sys.exit(f"heavy_guard: could not tie the job to this process (error {ctypes.get_last_error()}); not started")
    return job                                                        # the handle stays open as long as this process lives


def free_gb():
    if "HEAVY_TEST_FREE" in os.environ:
        return float(os.environ["HEAVY_TEST_FREE"])

    class MS(ctypes.Structure):
        _fields_ = [("len", ctypes.c_ulong), ("load", ctypes.c_ulong), *((n, ctypes.c_ulonglong) for n in ("total", "avail", "pt", "pa", "vt", "va", "ext"))]
    m = MS()
    m.len = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.avail / 2 ** 30


def busy(seconds=1.5):
    """threads the whole PC is using"""
    if "HEAVY_TEST_BUSY" in os.environ:
        return float(os.environ["HEAVY_TEST_BUSY"])

    def read():
        v = [ctypes.c_ulonglong() for _ in range(3)]
        k32.GetSystemTimes(*map(ctypes.byref, v))
        return [x.value for x in v]
    a = read()
    time.sleep(seconds)
    idle, kernel, user = (y - x for x, y in zip(a, read()))           # kernel time has the idle time in it
    return os.cpu_count() * (1 - idle / max(1, kernel + user))


def born(pid):
    """when a living process started; None when it is gone (a number is used again by Windows, its birth is not)"""
    h = k32.OpenProcess(0x1000, False, int(pid))                      # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return None
    code, t = ctypes.c_ulong(), [ctypes.c_ulonglong() for _ in range(4)]
    k32.GetExitCodeProcess(h, ctypes.byref(code))
    k32.GetProcessTimes(h, *map(ctypes.byref, t))
    k32.CloseHandle(h)
    return t[0].value if code.value == 259 else None                  # STILL_ACTIVE


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


@contextlib.contextmanager
def door():
    """one agent at a time looks and writes; Windows opens it again when a process dies inside"""
    JOBS.mkdir(exist_ok=True)
    with open(JOBS / "door", "a+b") as f:
        while True:
            try:
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                break
            except OSError:
                time.sleep(0.05)
        try:
            yield
        finally:
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_UNLCK, 1)


def write(path, d):
    t = path.with_name(path.name + f".{os.getpid()}.new")
    t.write_text(json.dumps(d), encoding="utf-8")
    os.replace(t, path)


def lane_file(lane):
    return ROOT / f".heavy_lock_{lane}"


def jobs():
    """(running, waiting), oldest first; what dead processes left is cleared away. Called behind the door."""
    run, wait = [], []
    for p in JOBS.glob("*.job"):
        d = load(p)
        if d is None or born(d["pid"]) != d["born"]:
            p.unlink(missing_ok=True)
        else:
            (run if d.get("started") else wait).append(d)
    mine = {d["pid"] for d in run}
    for lane, kind in LANES.items():                                  # a guard started before 2026-12-19 knows only the lane's file
        d = load(lane_file(lane))
        if d and born(d.get("pid", 0)) and d["pid"] not in mine:
            run.append({**R["kinds"][kind], "name": d["name"], "pid": d["pid"], "who": "?", "lanes": [lane], "asked": 0, "started": 1, "since": d.get("since", "")})
    return sorted(run, key=lambda d: d["asked"]), sorted(wait, key=lambda d: d["asked"])


def obstacle(me, run, wait, used, free, now=None):
    """why a job cannot start now; None: it can"""
    now = now or time.time()
    lim = R["limits"]
    for d in run:
        if d.get("alone") or me.get("alone"):
            return f"{d['name']} runs" + (" alone" if d.get("alone") else "")
        for ln in set(me["lanes"]) & set(d["lanes"]):
            return f"{d['name']} holds the {ln} lane"
        if ("gazebo" in me["lanes"] and d.get("flies")) or ("gazebo" in d["lanes"] and me.get("flies")):
            return f"{d['name']}: a simulator without a slot flies with no other"
    asked = sum(d["threads"] for d in run)
    used = max(0.0, used - sum(d.get("idle", 0) for d in run))         # a background job's threads give way at once: no flight waits for them
    if me.get("idle") and any(d.get("idle") for d in run):
        return f"{next(d['name'] for d in run if d.get('idle'))}: one background job at a time"
    most = lim["threads_with_flights"] if me.get("flies") or any(d.get("flies") for d in run) else lim["threads"]
    if run and me["threads"] + max(asked, used) > most:
        return f"{me['threads']:g} threads beside {max(asked, used):.0f} in use, {most} at most" + (" while something flies" if most != lim["threads"] else "")
    coming = sum(d["gb"] for d in run if now - d["started"] < SETTLE_S)
    need = max(me.get("min_free", 0), lim["free_gb"], me["gb"] + lim["free_gb"] / 2)        # with its own share taken, half the limit stays
    if free - coming < need:
        return f"{free:.0f} GB of memory free" + (f", {coming:g} of it promised" if coming else "") + f", {need:g} wanted"
    if me["vram"] and me["vram"] + sum(d["vram"] for d in run) > lim["vram_gb"]:
        return f"{me['vram']:g} GB of the NVIDIA card beside {sum(d['vram'] for d in run):g}, {lim['vram_gb']} at most"
    has = lambda d: sum(q.get("who") == d.get("who") for q in run)       # noqa: E731  jobs this agent has running already
    for d in wait:                                                    # whoever has fewer running goes first, then whoever asked first
        long = now - d["asked"] > OVERTAKE_S and d["asked"] < me["asked"]
        if d["pid"] == me["pid"] or ((has(d), d["asked"]) >= (has(me), me["asked"]) and not long):
            continue
        if d.get("alone"):
            return f"{d['name']} waits for a quiet PC"
        if not me.get("alone") and obstacle(d, run + [{**me, "started": now}], [], used, free, now):
            if obstacle(d, run, [], used, free, now) is None:
                return f"{d['name']} is next"                          # it fits now and would not beside this one
            if now - d["asked"] > OVERTAKE_S:
                return f"{d['name']} has waited {(now - d['asked']) / 60:.0f} minutes and goes first"
    return None


def who():
    return os.environ.get("HEAVY_WHO") or (os.environ.get("CLAUDE_CODE_SESSION_ID") or "?")[:8]


def notes(hours):
    out = []
    if BOARD.exists():
        for ln in BOARD.read_text(encoding="utf-8").splitlines():
            with contextlib.suppress(ValueError):
                d = json.loads(ln)
                if time.time() - d["t"] < 3600 * hours:
                    out.append(d)
    return out


def show(n):
    print(f"  {time.strftime('%m-%d %H:%M', time.localtime(n['t']))} {n['who']}" + (f" to {n['to']}" if n.get("to") else "") + f": {n['text']}")


def status():
    used, free = busy(), free_gb()
    with door():
        run, wait = jobs()
    for lane in LANES:                                                # these two lines are read by scripts: keep their form
        h = next((d for d in run if lane in d["lanes"]), None)
        print(f"{lane}:", {"name": h["name"], "pid": h["pid"], "since": h["since"]} if h else "free")
    print(f"free memory {free:.1f} GB")
    flying = any(d.get("flies") for d in run)
    print(f"threads: {used:.0f} of {os.cpu_count()} busy, {sum(d['threads'] for d in run):g} asked for by jobs, "
          f"{R['limits']['threads_with_flights' if flying else 'threads']} allowed" + (" while something flies" if flying else ""))
    for d in run:
        end = f", expected to end {time.strftime('%H:%M', time.localtime(d['started'] + 60 * d['for']))}" if d.get("for") else ""
        print(f"  runs:  {d['name']} ({d['who']}) since {d['since'][11:16]}: {d['threads']:g} threads, {d['gb']:g} GB, {d['vram']:g} GB of the card{end}")
    for d in wait:
        print(f"  waits: {d['name']} ({d['who']}) since {d['since'][11:16]}: {obstacle(d, run, wait, used, free) or 'about to start'}")
    fits = [f"{n}" for n, v in R["kinds"].items() if not obstacle({**v, "lanes": [], "asked": time.time() + 1, "pid": 0}, run, wait, used, free)]
    print("fits now: " + (", ".join(fits) or "nothing"))
    last = notes(12)[-6:]
    if last:
        print("notes (all: board):")
        for n in last:
            show(n)


def option(a, name, default=None):
    if name in a[:a.index("--")] if "--" in a else name in a:
        i = a.index(name)
        v = a[i + 1]
        del a[i:i + 2]
        return v
    return default


def run(a):
    if "--" not in a:
        sys.exit(__doc__)
    lane, also, kind = option(a, "--lane"), option(a, "--also"), option(a, "--kind")
    asked = {k: option(a, f"--{k}") for k in ("threads", "gb", "vram", "for")}
    min_free = float(option(a, "--min-free-gb", 0))
    alone = "--alone" in a[:a.index("--")]
    if alone:
        a.remove("--alone")
    lanes = [x for x in (lane, also) if x]
    if not (lanes or kind or alone):
        lanes = ["rtx"]                                               # as it always was without --lane
    if set(lanes) - set(LANES) or len(set(lanes)) != len(lanes):
        sys.exit("--lane and --also: gazebo or rtx, two different ones")
    if kind and kind not in R["kinds"]:
        sys.exit(f"--kind: one of {', '.join(R['kinds'])} (tools/pc_resources.json)")
    d = dict(R["kinds"][kind or (LANES[lanes[0]] if lanes else "small")])
    d.pop("note", None)
    if lanes and not kind:
        d["flies"] = "gazebo" in lanes
    d |= {k: float(v) for k, v in asked.items() if v is not None}
    name, cmd = a[1], a[a.index("--") + 1:]
    d |= {"name": name, "who": who(), "pid": os.getpid(), "born": born(os.getpid()), "lanes": lanes, "alone": alone, "min_free": min_free, "asked": time.time(),
          "since": time.strftime("%Y-%m-%d %H:%M:%S")}
    mine, said = JOBS / f"{os.getpid()}.job", 0.0
    while True:
        used, free = busy(), free_gb()
        with door():
            running, waiting = jobs()
            why = obstacle(d, running, waiting, used, free)
            if why is None:
                d |= {"started": time.time(), "since": time.strftime("%Y-%m-%d %H:%M:%S")}
                for ln in lanes:
                    write(lane_file(ln), {"name": name, "pid": d["pid"], "since": d["since"]})
            write(mine, d)
        if why is None:
            break
        if time.time() - said > 300:
            print(f"heavy_guard: {name} waiting ({why})", flush=True)
            said = time.time()
        time.sleep(1)
    print(f"heavy_guard: {name} starts {time.strftime('%H:%M:%S')}", flush=True)
    job = end_children_with_me()  # noqa: F841
    code = 1
    try:
        code = subprocess.call(cmd)
    finally:
        with door():
            mine.unlink(missing_ok=True)
            for ln in lanes:
                if (load(lane_file(ln)) or {}).get("pid") == os.getpid():
                    lane_file(ln).unlink(missing_ok=True)
    print(f"heavy_guard: {name} ended {time.strftime('%H:%M:%S')} (exit {code})", flush=True)
    sys.exit(code)


def test():
    now, K = time.time(), R["kinds"]
    j = lambda kind, n=1, lanes=(), age=600, **kw: {**K[kind], "name": f"{kind}{n}", "pid": n, "lanes": list(lanes), "asked": now - age, "started": now - age, **kw}  # noqa: E731
    new = lambda kind, lanes=(), **kw: {**j(kind, 99, lanes, 0), "started": 0, **kw}  # noqa: E731
    o = lambda me, run, wait=(), used=0., free=40.: obstacle(me, run, list(wait), used, free, now)  # noqa: E731
    keep = dict(R["limits"])
    R["limits"].update(threads=28, threads_with_flights=16, free_gb=12, vram_gb=14)
    f = {**K["flight"], "threads": 6}
    assert o({**new("flight"), **f}, []) is None and o({**new("flight"), **f}, [{**j("flight"), **f}]) is None
    assert "threads" in o({**new("flight"), **f}, [{**j("flight", i), **f} for i in (1, 2)])
    assert o({**new("flight"), "threads": 3}, [j("flight", i, threads=3) for i in (1, 2, 3, 4)]) is None          # lighter flights: more of them
    assert o(new("training", threads=5), [j("flight", 1, threads=6)]) is None and "threads" in o(new("training", threads=5), [j("flight", i, threads=6) for i in (1, 2)])
    assert "slot" in o(new("flight", ["gazebo"]), [j("flight")]) and "slot" in o(new("flight"), [j("flight", 1, ["gazebo"])])
    assert "lane" in o(new("training", ["rtx"]), [j("training", 1, ["rtx"])]) and o(new("training", ["rtx"], gb=1), [j("small")]) is None
    assert "threads" in o(new("small"), [j("small")], used=27.) and o(new("small"), [], used=31.) is None           # the first job never waits for other programs
    assert "memory" in o(new("small"), [], free=11.) and "promised" in o(new("small"), [j("training", 1, age=10, gb=14)], free=25.) and o(new("small"), [j("training", 1, gb=14)], free=25.) is None
    assert "memory" in o(new("training", gb=14), [], free=17.) and o(new("training", gb=14), [], free=21.) is None
    assert "card" in o(new("render", vram=10), [j("training", 1, vram=5)])
    alone = new("small", alone=True)
    assert o(alone, []) is None and "runs" in o(alone, [j("small")]) and "alone" in o(new("small"), [j("small", alone=True)])
    assert "quiet" in o(new("small"), [], [j("small", 5, age=5, alone=True, started=0)])
    big = j("replay", 5, age=30 * 60, started=0, threads=13)
    assert "goes first" in o(new("flight", threads=6), [j("flight", 1, threads=6)], [big]) and o(new("flight", threads=6), [j("flight", 1, threads=6)], [{**big, "asked": now - 60}]) is None
    same, two = j("flight", 5, age=20, started=0, threads=6), [j("flight", 1, threads=6)]
    assert "is next" in o(new("flight", threads=6), two, [same]) and o({**same, "pid": 5}, two, [new("flight", threads=6)]) is None        # equal jobs: in order
    many = [j("flight", 1, who="a"), j("flight", 2, who="a", threads=3)]
    assert o(new("flight", who="b", threads=3), many, [{**same, "who": "a", "threads": 3}], used=9.) is None       # one agent's queue does not keep the other out
    back = j("background", 7)
    assert o(new("flight", threads=3), [j("flight", i, threads=3) for i in (1, 2, 3)] + [back], used=9. + back["idle"]) is None       # it keeps no flight waiting
    assert "threads" in o(new("flight", threads=3), [j("flight", i, threads=3) for i in (1, 2, 3)] + [back], used=14. + back["idle"])  # other work still does
    assert o(new("background"), [j("flight", i, threads=3) for i in (1, 2, 3, 4)], used=13.) is None and "one background" in o(new("background"), [back])
    R["limits"].update(keep)
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        env = {**os.environ, "HEAVY_DIR": t, "HEAVY_TEST_BUSY": "0", "HEAVY_TEST_FREE": "60", "HEAVY_WHO": "tester"}
        me = [sys.executable, "-I", __file__]
        log = Path(t) / "log"
        step = lambda n, s: [sys.executable, "-I", "-c", f"import time; f=open(r'{log}','a'); f.write('{n} on {{:.2f}}\\n'.format(time.time())); f.flush(); time.sleep({s}); f.write('{n} off {{:.2f}}\\n'.format(time.time()))"]  # noqa: E731
        go = lambda n, s, *opt: subprocess.Popen([*me, "run", *opt, n, "--", *step(n, s)], env=env, stdout=subprocess.PIPE, text=True)  # noqa: E731
        P = [go("a", 3, "--kind", "small"), go("b", 3, "--kind", "small")]
        time.sleep(1.5)
        P += [go("lane1", 2, "--lane", "rtx", "--gb", "1")]
        time.sleep(.5)
        P += [go("lane2", 1, "--lane", "rtx", "--gb", "1")]
        s = subprocess.run([*me, "status"], env=env, capture_output=True, text=True).stdout
        subprocess.run([*me, "say", "hello there", "--to", "all"], env=env)
        b = subprocess.run([*me, "board"], env=env, capture_output=True, text=True).stdout
        for p in P:
            assert p.wait(60) == 0
        T = {tuple(x.split()[:2]): float(x.split()[2]) for x in log.read_text().splitlines()}
        assert T["a", "on"] < T["b", "off"] and T["b", "on"] < T["a", "off"] and T["lane1", "on"] < T["a", "off"], "side by side"
        assert T["lane2", "on"] >= T["lane1", "off"], "one at a time in a lane"
        assert s.startswith("gazebo: free\nrtx: {'name': 'lane1'") and "free memory 60.0 GB" in s and "waits: lane2 (tester)" in s, s
        assert "tester to all: hello there" in b, b
        assert not list((Path(t) / ".heavy_jobs").glob("*.job")) and not list(Path(t).glob(".heavy_lock_*"))
        dead = subprocess.Popen([*me, "run", "--kind", "small", "killed", "--", *step("k", 30)], env=env, stdout=subprocess.DEVNULL)
        while "k on" not in log.read_text():
            time.sleep(.1)
        dead.kill()
        dead.wait()
        assert "killed" not in subprocess.run([*me, "status"], env=env, capture_output=True, text=True).stdout.split("notes")[0], "a killed job is cleared away"
    print("ok")


def main():
    a = sys.argv[1:]
    if a[:1] == ["status"]:
        status()
    elif a[:1] == ["run"]:
        run(a)
    elif a[:1] == ["say"] and len(a) > 1:
        to = option(a, "--to")
        with door(), open(BOARD, "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": time.time(), "who": who(), "to": to, "text": " ".join(a[1:])}, ensure_ascii=False) + "\n")
    elif a[:1] == ["board"]:
        for n in notes(float(a[1]) if len(a) > 1 else 12) or [None]:
            show(n) if n else print("no notes")
    elif a[:1] == ["test"]:
        test()
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
