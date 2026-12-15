"""Runs on the Pi, all night, by itself: the node's real work measured over and over, and the camera's own numbers.

    nohup python3 night.py OUT_DIR --until 07:30 [--short] &

One round (about 45 minutes), repeated until the time given:
  camera     a few seconds of the camera reduced to numbers (camera_numbers.py; no picture is kept)
  idle       two minutes of nothing, for comparison
  detect     the Pi's detector, tracker and both shirt classifiers on a recorded simulated clip in real time
  all_t4     the same with the ground speed running beside it; the detector on 4, 3 and 2 of the Pi's cores
  all_t3
  all_t2
             in these the real camera runs at 30 frames a second beside it, its frames thrown away
  all_t2_g25 as all_t2 with the ground speed worked out on a quarter-size picture
  all_t2_c1  as all_t2 with the classifiers on one core and 120 ground points
  live       the whole chain on the live camera: the Pi's detector and the ground speed
  chip       the camera's own detector (stock YOLO11n on the sensor) at 30 frames a second
  chip14     the same at 14 frames a second, which gives a result on every frame (finding 153); chip14_gf with the ground speed
The first round begins with a soak: all_t4 for an hour without a break.
Every 5 s: each core's load, temperature, clock, throttle flags and memory (system.csv). It stops by itself at 82 degrees
or on an under-voltage flag. Nothing here talks to the flight controller.
"""
import argparse
import csv
import os
import re
import signal
import subprocess
import sys
import threading
import time

HOME = os.path.expanduser("~")
NODE, CONF = HOME + "/node_src/build/node/vision_replay", HOME + "/node_src/node/config/bench.conf"
CLIP = HOME + "/bench/night_load.avi"
ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--until", default="07:30")
ap.add_argument("--short", action="store_true", help="one quick round, to try it")
ap.add_argument("--no-soak", action="store_true")
ap.add_argument("--camera-only", action="store_true", help="only the parts that use the live camera")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
now = time.localtime()
hh, mm = map(int, a.until.split(":"))
end = time.mktime((now.tm_year, now.tm_mon, now.tm_mday, hh, mm, 0, 0, 0, -1))
if end <= time.time():
    end += 86400
phase, stop, procs = "start", threading.Event(), []


def say(s):
    with open(a.out + "/night.log", "a") as f:
        f.write(time.strftime("%F %T ") + s + "\n")


def vc(*c):
    return subprocess.run(["vcgencmd", *c], capture_output=True, text=True).stdout.strip()


def halt(why):
    say("STOPPED: " + why)
    stop.set()
    for p in procs:
        if p.poll() is None:
            p.terminate()


def sampler():
    def cpu():
        return [[int(x) for x in ln.split()[1:8]] for ln in open("/proc/stat") if re.match(r"cpu\d", ln)]
    with open(a.out + "/system.csv", "a", newline="") as f:
        w = csv.writer(f)
        if f.tell() == 0:
            w.writerow(["time", "phase", "core0", "core1", "core2", "core3", "temp_c", "arm_mhz", "throttled", "mem_free_mb"])
        last = cpu()
        while not stop.wait(5):
            c = cpu()
            load = [round(100 * (1 - (n[3] + n[4] - o[3] - o[4]) / max(1, sum(n) - sum(o)))) for n, o in zip(c, last)]
            last = c
            t = float(re.sub(r"[^0-9.]", "", vc("measure_temp")))
            th = int(vc("get_throttled").split("=")[1], 16)
            mem = next(int(ln.split()[1]) // 1024 for ln in open("/proc/meminfo") if ln.startswith("MemAvailable"))
            w.writerow([time.strftime("%F %T"), phase, *load, t, int(vc("measure_clock", "arm").split("=")[1]) // 1000000, hex(th), mem])
            f.flush()
            if t >= 82:
                halt(f"{t} degrees")
            if th & 1:
                halt("under-voltage")


def run(cmd, log, limit):
    with open(log, "a") as f:
        p = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT)
        procs.append(p)
        try:
            p.wait(timeout=limit)
        except subprocess.TimeoutExpired:
            p.send_signal(signal.SIGTERM)
            try:
                p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait()
            return "time limit"
        procs.remove(p)
        return p.returncode


def load(name, seconds, *keys):
    """The recorded clip again and again for this long, the real camera running beside it."""
    global phase
    phase = name
    d = f"{a.out}/logs/{n:02d}_{name}"
    os.makedirs(d, exist_ok=True)
    cam = subprocess.Popen(["rpicam-vid", "-n", "-t", "0", "--codec", "yuv420", "--width", "1280", "--height", "960", "--framerate", "30",
                            "-o", "/dev/null"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    procs.append(cam)
    t = time.time()
    while time.time() - t < seconds and not stop.is_set():
        r = run([NODE, CONF, "frame_source=video", "video_path=" + CLIP, "video_realtime=true", "truth_port=0",
                 # the clip is an upright, wide one; the config file has the mounted camera and its chip since 2026-12-12
                 "detector=yolo", "camera_roll_deg=0", "image_width=1280", "image_height=960", "camera_pitch_deg=-25", "log_dir=" + d,
                 "camera_pitch_deg=-22", "tracker_first_miss_gate_h=0.4", *keys], d + "/out.txt", 180)
        if r != 0:
            say(f"{name}: the node ended with {r}")
            time.sleep(5)
    cam.terminate()
    try:
        cam.wait(timeout=10)
    except subprocess.TimeoutExpired:
        cam.kill()
    time.sleep(3)


def live(name, seconds, *keys):
    global phase
    phase = name
    d = f"{a.out}/logs/{n:02d}_{name}"
    os.makedirs(d, exist_ok=True)
    r = run([NODE, CONF, "frame_source=camera", "truth_port=0", "log_dir=" + d, f"duration_s={seconds}", "detector=yolo", "camera_fps=30", *keys],
            d + "/out.txt", seconds + 120)
    if r != 0:
        say(f"{name}: the node ended with {r}")
    time.sleep(3)


GF = ("ground_flow=true", "gf_scale=0.5")
threading.Thread(target=sampler, daemon=True).start()
say(f"start, until {time.strftime('%F %H:%M', time.localtime(end))}, pid {os.getpid()}")
n, k = 0, (0.2 if a.short else 1.0)
while time.time() < end and not stop.is_set():
    n += 1
    say(f"round {n}")
    steps = [("camera", lambda: run([sys.executable, os.path.dirname(os.path.abspath(__file__)) + "/camera_numbers.py", a.out],
                                    a.out + "/camera_numbers.log", 90)),
             ("idle", lambda: stop.wait(120 * k)),
             ("detect", lambda: load("detect", 240 * k)),
             ("all_t4", lambda: load("all_t4", 240 * k, *GF)),
             ("all_t3", lambda: load("all_t3", 240 * k, *GF, "detector_threads=3")),
             ("all_t2", lambda: load("all_t2", 240 * k, *GF, "detector_threads=2")),
             ("all_t2_g25", lambda: load("all_t2_g25", 240 * k, "ground_flow=true", "gf_scale=0.25", "detector_threads=2")),
             ("all_t2_c1", lambda: load("all_t2_c1", 240 * k, *GF, "detector_threads=2", "classifier_threads=1", "gf_max_points=120")),
             ("live", lambda: live("live", int(300 * k), "imx500_network=", *GF)),
             ("live_t2_g25", lambda: live("live_t2_g25", int(300 * k), "imx500_network=", "ground_flow=true", "gf_scale=0.25", "detector_threads=2")),
             ("chip", lambda: live("chip", int(300 * k), "detector=camera", "identity=colour")),
             ("chip14", lambda: live("chip14", int(300 * k), "detector=camera", "identity=colour", "camera_fps=14")),
             ("chip14_gf", lambda: live("chip14_gf", int(300 * k), "detector=camera", "identity=colour", "camera_fps=14", *GF))]
    if a.camera_only:
        steps = [x for x in steps if x[0] in ("camera", "idle", "live", "live_t2_g25", "chip14", "chip14_gf")]
    if n == 1 and not a.short and not a.no_soak:
        steps.insert(1, ("soak", lambda: load("soak", 3600, *GF)))
    for phase_name, step in steps:
        if stop.is_set() or time.time() > end:
            break
        phase = phase_name
        step()
    if a.short:
        break
phase = "done"
time.sleep(6)
say("finished" if not stop.is_set() else "ended early")
stop.set()
