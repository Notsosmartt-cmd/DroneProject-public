"""Run a command and start it again when it hangs.   python -I tools/run_watched.py --watch DIR [--minutes 10] [--tries 4] -- COMMAND ...

It hangs when nothing under DIR has changed for --minutes: the whole tree of processes is ended and the command started again.
Written 2026-12-16: the second training run of cls_p_control stood still for 16 minutes with its data workers waiting on each
other, no error, the graphics card idle. Exit code: the command's; 124 when every try hung."""
import argparse
import subprocess
import sys
import time
from pathlib import Path

a = argparse.ArgumentParser()
a.add_argument("--watch", required=True)
a.add_argument("--minutes", type=float, default=10)
a.add_argument("--tries", type=int, default=4)
a.add_argument("cmd", nargs=argparse.REMAINDER)
a = a.parse_args()
cmd = a.cmd[1:] if a.cmd[:1] == ["--"] else a.cmd


def newest(d):
    t = 0.0
    for p in Path(d).rglob("*"):
        try:
            t = max(t, p.stat().st_mtime)
        except OSError:
            pass
    return t


for n in range(1, a.tries + 1):
    start = time.time()
    p = subprocess.Popen(cmd)
    try:
        while p.poll() is None:
            time.sleep(5)
            if time.time() - max(start, newest(a.watch)) > 60 * a.minutes:
                print(f"run_watched: {time.strftime('%H:%M:%S')} nothing new under {a.watch} for {a.minutes:g} min: ended, try {n} of {a.tries}", file=sys.stderr, flush=True)
                subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, check=False)
                p.wait()
                break
        else:
            sys.exit(p.returncode)
    except KeyboardInterrupt:
        subprocess.run(["taskkill", "/PID", str(p.pid), "/T", "/F"], capture_output=True, check=False)
        raise
sys.exit(124)
