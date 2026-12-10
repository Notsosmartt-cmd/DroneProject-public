"""Log what is using the PC while renders or training run: processor by process, clock speed, memory, both graphics cards.

    python tools/usage_log.py OUT.csv [--every 5] [--minutes 240]        (needs psutil; stop with Ctrl-C or by creating OUT.csv.stop)
    python tools/usage_log.py --report OUT.csv

Each row: time; total processor use (%); the P-cores' and E-cores' mean clock as a share of the nominal 3.0 GHz (Windows'
"% Processor Performance": 180 = 5.4 GHz); the processor's package power (W); free memory; NVIDIA use and memory (nvidia-smi); then the six busiest process
groups with the logical processors' worth of work each used since the last row (1.0 = one thread flat out). Processes
are grouped by name: blender (renders), python (render queue, training, scoring), vmmemWSL (everything inside WSL: PX4,
Gazebo, model exports), and so on. Blender prepares each still on one thread, so one Blender shows as about 1.0 however
many cores are free; that is why the processor looks idle while renders wait on it.
--report prints the mean and peak for each column and each process group's share of the processor work.
"""
import csv
import subprocess
import sys
import time
from collections import defaultdict
from pathlib import Path


def clocks():
    """Mean '% Processor Performance' of the P-core threads (logical 0-15 on the i9-13900K) and the E-cores (16-31)."""
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command",
                              "(Get-Counter '\\Processor Information(*)\\% Processor Performance').CounterSamples | "
                              "Where-Object { $_.InstanceName -match '^0,\\d+$' } | ForEach-Object { $_.InstanceName + '=' + [int]$_.CookedValue }"],
                             capture_output=True, text=True, timeout=20).stdout.split()
        vals = {int(x.split("=")[0].split(",")[1]): int(x.split("=")[1]) for x in out if "=" in x}
        p = [v for k, v in vals.items() if k < 16]
        e = [v for k, v in vals.items() if k >= 16]
        return (round(sum(p) / len(p)) if p else "", max(p) if p else "", round(sum(e) / len(e)) if e else "")
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return ("", "", "")


def package_watts():
    """Processor package power from Windows' Energy Meter counter (the processor's own RAPL figure, the one HWMonitor shows
    as Powers > Package). Temperatures are not offered by Windows on this board; they need HWMonitor's or AIDA64's log."""
    try:
        out = subprocess.run(["powershell", "-NoProfile", "-Command",
                              r"[int]((Get-Counter '\Energy Meter(rapl_package0_pkg)\Power').CounterSamples[0].CookedValue / 1000)"],
                             capture_output=True, text=True, timeout=20).stdout.strip()
        return int(out)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return ""


def nvidia():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=20).stdout.split(",")
        return int(out[0]), int(out[1])
    except (OSError, ValueError, IndexError, subprocess.TimeoutExpired):
        return "", ""


def log(path, every, minutes):
    import psutil
    stop = Path(str(path) + ".stop")
    stop.unlink(missing_ok=True)
    seen = {}
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time", "cpu_pct", "p_clock_pct", "p_clock_max_pct", "e_clock_pct", "package_w", "free_gb", "nvidia_pct", "nvidia_mb", "top_processes"])
        psutil.cpu_percent(None)
        t_end = time.time() + minutes * 60
        last = time.time()
        while time.time() < t_end and not stop.exists():
            time.sleep(every)
            now = time.time()
            dt, last = now - last, now
            work = defaultdict(float)
            for p in psutil.process_iter(["pid", "name", "cpu_times"]):
                try:
                    ct = p.info["cpu_times"]
                    total = ct.user + ct.system
                except (psutil.Error, AttributeError, TypeError):
                    continue
                key = (p.info["pid"], p.info["name"])
                if p.info["pid"] == 0:              # the idle process is not work
                    continue
                if key in seen:
                    work[(p.info["name"] or "?").replace(".exe", "")] += max(0.0, total - seen[key]) / dt
                seen[key] = total
            top = sorted(work.items(), key=lambda x: -x[1])[:6]
            w.writerow([time.strftime("%H:%M:%S"), round(psutil.cpu_percent(None)), *clocks(), package_watts(),
                        round(psutil.virtual_memory().available / 2**30, 1), *nvidia(),
                        "; ".join(f"{n}={v:.1f}" for n, v in top if v >= 0.05)])
            f.flush()


def report(path):
    rows = list(csv.DictReader(open(path)))
    if not rows:
        sys.exit("no rows")

    def col(name):
        return [float(r[name]) for r in rows if r[name] not in ("", None)]

    print(f"{len(rows)} samples, {rows[0]['time']} to {rows[-1]['time']}")
    for name, label in (("cpu_pct", "processor use %"), ("p_clock_pct", "P-core clock, % of 3.0 GHz"), ("e_clock_pct", "E-core clock, % of 3.0 GHz"), ("package_w", "processor package W"),
                        ("free_gb", "free memory GB"), ("nvidia_pct", "NVIDIA use %"), ("nvidia_mb", "NVIDIA memory MB")):
        v = col(name) if name in rows[0] else []
        if v:
            print(f"  {label:28s} mean {sum(v) / len(v):7.1f}   min {min(v):7.1f}   max {max(v):7.1f}")
    work = defaultdict(float)
    for r in rows:
        for item in filter(None, (x.strip() for x in r["top_processes"].split(";"))):
            if "=" not in item:
                continue
            n, v = item.rsplit("=", 1)
            work[n] += float(v)
    total = sum(work.values()) or 1.0
    print("  processor work by process group (mean logical processors, share):")
    for n, v in sorted(work.items(), key=lambda x: -x[1])[:8]:
        print(f"    {n:18s} {v / len(rows):5.2f}  {v / total:5.0%}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "--report":
        report(a[1])
    else:
        log(a[0], float(a[a.index("--every") + 1]) if "--every" in a else 5.0, float(a[a.index("--minutes") + 1]) if "--minutes" in a else 240.0)
