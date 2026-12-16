"""Run heavy jobs on this PC in lanes, one job per lane, with memory headroom (problem S9, finding 91).

    python -I tools/heavy_guard.py run [--lane gazebo|rtx] [--also gazebo|rtx] [--min-free-gb N] NAME -- COMMAND [ARGS ...]
    python -I tools/heavy_guard.py status                             who holds each lane, free memory

Lanes (the owner's decision, 2026-12-10 08:30: run jobs side by side where it is safe):
  gazebo  a Gazebo round: PX4, Gazebo drawing on the AMD card, the node on the processor (only one PX4 can run anyway)
  rtx     Blender renders (render_queue.py with its own two processes), training, crop preparation: the NVIDIA card
One job holds a lane at a time, so the two lanes together are one Gazebo round beside one RTX job. Before a job starts,
at least --min-free-gb of physical memory must be free (default 12): the memory is where the PC has been unstable.

--also LANE holds a second lane as well, so the job runs with nothing in that lane (optional). After the second stop
of 2026-12-10 (13:36, a Gazebo round beside Blender renders, finding 107) renders took both lanes for a few hours; the
owner decided at 19:00 that renders and Gazebo rounds keep running side by side.

History: from 03:30 to 08:30 on 2026-12-10 every heavy job took one shared slot, after the PC stopped at 03:18 under a
Gazebo round, two Blender processes and training started together without any check.

A heavy job is anything that loads a graphics card or many gigabytes: a Gazebo round (PX4 + Gazebo + the node), a
Blender render queue or a single Blender run, classifier or detector training, a crop preparation pass. On 2026-12-10
at 03:18 the PC stopped with a bugcheck while a Gazebo round, two Blender processes and a training run were all going;
every whole-PC stop since 2026-11-26 came under combined load. Until the memory runs at its standard speed and passes a
test (the hardware work order, problem S9), heavy jobs take turns:

  - one slot, held through a lock file (G:\\DroneProject\\.heavy_lock, git-ignored) that names the job and its process;
    a lock whose process is gone is taken over;
  - before starting, at least --min-free-gb of physical memory free (default 16), checked again every 2 s while waiting.

Light work (scoring, editing, the wiki, ssh to the Pi) needs no slot. WSL jobs are run through this guard from Windows
(the command is `wsl -d Ubuntu-24.04 bash ...`), so Windows and WSL share the one slot.
"""
import ctypes
import json
import os
import subprocess
import sys
import time
from pathlib import Path

LOCK_DIR = Path(__file__).resolve().parents[1]
LOCK = LOCK_DIR / ".heavy_lock"          # set per lane in main()


def end_children_with_me():
    """Put this process and everything it starts into a Windows job that ends with it: a guard that was killed left its job
    running while the lane looked free, and two trainings wrote the same models (2026-12-16 00:18)."""
    class Basic(ctypes.Structure):
        _fields_ = [("t1", ctypes.c_int64), ("t2", ctypes.c_int64), ("flags", ctypes.c_uint32), ("w1", ctypes.c_size_t), ("w2", ctypes.c_size_t),
                    ("n", ctypes.c_uint32), ("aff", ctypes.c_size_t), ("prio", ctypes.c_uint32), ("sched", ctypes.c_uint32)]

    class Ext(ctypes.Structure):
        _fields_ = [("basic", Basic), ("io", ctypes.c_uint64 * 6), ("m", ctypes.c_size_t * 4)]
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetInformationJobObject.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32]
    k.AssignProcessToJobObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    job, e = k.CreateJobObjectW(None, None), Ext()
    e.basic.flags = 0x2000                                            # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if not (job and k.SetInformationJobObject(job, 9, ctypes.byref(e), ctypes.sizeof(e)) and k.AssignProcessToJobObject(job, k.GetCurrentProcess())):
        sys.exit(f"heavy_guard: could not tie the job to this process (error {ctypes.get_last_error()}); not started")
    return job                                                        # the handle stays open as long as this process lives


def free_gb():
    class MS(ctypes.Structure):
        _fields_ = [("len", ctypes.c_ulong), ("load", ctypes.c_ulong), ("total", ctypes.c_ulonglong), ("avail", ctypes.c_ulonglong),
                    ("pt", ctypes.c_ulonglong), ("pa", ctypes.c_ulonglong), ("vt", ctypes.c_ulonglong), ("va", ctypes.c_ulonglong),
                    ("ext", ctypes.c_ulonglong)]
    m = MS()
    m.len = ctypes.sizeof(MS)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.avail / 2 ** 30


def alive(pid):
    h = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))   # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return False
    code = ctypes.c_ulong()
    ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(h)
    return code.value == 259                                          # STILL_ACTIVE


def holder():
    try:
        d = json.loads(LOCK.read_text())
    except (OSError, ValueError):
        return None
    return d if alive(d.get("pid", 0)) else None


def take(name):
    """Create the lock file (the global LOCK) atomically; True when this process now holds the slot."""
    try:
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except OSError:
        # the file exists: take it over only when its process is gone (never unlink a live holder's file, which let
        # two jobs start together on 2026-12-10 08:08 when both found the slot free in the same second)
        try:
            d = json.loads(LOCK.read_text())
        except (OSError, ValueError):
            if time.time() - LOCK.stat().st_mtime < 10:     # being written this instant
                return False
            d = {}
        if alive(d.get("pid", 0)):
            return False
        try:
            LOCK.unlink()
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except OSError:
            return False
    os.write(fd, json.dumps({"name": name, "pid": os.getpid(), "since": time.strftime("%Y-%m-%d %H:%M:%S")}).encode())
    os.close(fd)
    return True


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("run", "status"):
        sys.exit(__doc__)
    global LOCK
    if a[0] == "status":
        for lane in ("gazebo", "rtx"):
            LOCK = LOCK_DIR / f".heavy_lock_{lane}"
            print(f"{lane}:", holder() or "free")
        print(f"free memory {free_gb():.1f} GB")
        return
    lane = "rtx"
    if "--lane" in a:
        i = a.index("--lane")
        lane = a[i + 1]
        del a[i:i + 2]
    if lane not in ("gazebo", "rtx"):
        sys.exit("--lane gazebo or rtx")
    lanes = [lane]
    if "--also" in a:
        i = a.index("--also")
        if a[i + 1] not in ("gazebo", "rtx") or a[i + 1] == lane:
            sys.exit("--also: the other lane, gazebo or rtx")
        lanes.append(a[i + 1])
        del a[i:i + 2]
    lanes.sort()                                   # always take them in the same order
    min_free = 12.0
    if "--min-free-gb" in a:
        i = a.index("--min-free-gb")
        min_free = float(a[i + 1])
        del a[i:i + 2]
    name, cmd = a[1], a[a.index("--") + 1:]

    def lock_of(ln):
        global LOCK
        LOCK = LOCK_DIR / f".heavy_lock_{ln}"

    def release(held):
        for ln in held:
            lock_of(ln)
            h = holder()
            if h and h.get("pid") == os.getpid():
                LOCK.unlink(missing_ok=True)

    def take_all():
        held = []
        for ln in lanes:
            lock_of(ln)
            if not take(name):
                release(held)
                return False
            held.append(ln)
        return True

    def holders():
        out = []
        for ln in lanes:
            lock_of(ln)
            out.append(f"{ln}: {holder() or 'free'}")
        return "; ".join(out)

    said = 0.0
    while True:
        if free_gb() >= min_free and take_all():
            break
        if time.time() - said > 300:
            print(f"heavy_guard: {name} waiting ({holders()}; free memory {free_gb():.1f} GB, needs {min_free:g})", flush=True)
            said = time.time()
        time.sleep(2)      # short, so a job that starts again at once does not always win the lane
    print(f"heavy_guard: {name} starts {time.strftime('%H:%M:%S')}" + (f" (holds {' and '.join(lanes)})" if len(lanes) > 1 else ""), flush=True)
    job = end_children_with_me()  # noqa: F841
    try:
        code = subprocess.call(cmd)
    finally:
        release(lanes)
    print(f"heavy_guard: {name} ended {time.strftime('%H:%M:%S')} (exit {code})", flush=True)
    sys.exit(code)


if __name__ == "__main__":
    main()
