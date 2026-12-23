"""Fly the follow from many places (lens height, distance behind), with and without GPS, and keep every flight's record.

    python -I tools/follow_places.py run NAME --places 180x300,180x350 --modes gps,nogps --reps 2 [--build DIR] [--args "k=v ..."]
    python -I tools/follow_places.py table NAME [NAME ...]

Places are in centimetres. One flight at a time through tools/heavy_guard.py, all places before the next repeat, so a
run that is cut short still covers them all. Flights already saved are skipped, so the same command continues a stopped
run; a flight that gives no result (the simulator did not start, WSL stopped) is tried again up to three times.

Saved on this PC, per flight, in sim/flights/places/NAME/<flight>/ (git-ignored): the node's run, vision and ground-flow
logs, its messages, the simulator's log, the summary, PX4's estimator state, the true poses (flight.json.gz) and
result.json. One line per flight goes to tools/audit/results/follow_places/NAME.csv, and NAME.json says what was flown
(the settings, the node's build, the scripts' digest).
"""
import argparse
import csv
import gzip
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SAVE = REPO / "sim" / "flights" / "places"
RESULTS = REPO / "tools" / "audit" / "results" / "follow_places"


def wsl(script, *args, timeout=None):
    """Run a bash script text in WSL, arguments passed separately (no quoting through two shells)."""
    env = dict(os.environ, MSYS_NO_PATHCONV="1")
    return subprocess.run(["wsl", "-d", "Ubuntu-24.04", "bash", "-s", "--", *args], input=script.replace("\r", "").encode(),
                          capture_output=True, timeout=timeout, env=env)


def mnt(p):
    p = Path(p).resolve()
    return f"/mnt/{p.drive[0].lower()}{p.as_posix()[2:]}"


FLY = r"""
set -u
out=$HOME/node_logs/places_$1; set_=$2; build=$3; export PLACE_ARGS="$4"; export ASBUILT_TILT="$5" PLACE_WORLD="$6" PLACE_SECS="$7"
mkdir -p "$out"; rm -f "$out/manifest.tsv"
[ -f "$out/leg.sh" ] || cp ${DRONE_REPO:-/mnt/g/DroneProject}/tools/chain_gazebo_leg.sh "$out/leg.sh"     # frozen: the repo's may change
bash ${DRONE_REPO:-/mnt/g/DroneProject}/sim/gazebo/stop_sim.sh > /dev/null 2>&1
REPO_OVERRIDE=${DRONE_REPO:-/mnt/g/DroneProject} BUILD=$build bash "$out/leg.sh" "$out" "$set_" < /dev/null > "$out/driver.log" 2>&1
"""
KEEP = r"""
set -u
out=$HOME/node_logs/places_$1; dest=$2
d=$(tail -1 "$out/manifest.tsv" | cut -f6); [ -d "$d" ] || { echo "no logs"; exit 3; }
mkdir -p "$dest"; cp "$d"/* "$dest"/ && cp "$out/manifest.tsv" "$dest/"
[ -f "$HOME/node_logs/place_flight.json" ] && gzip -c "$HOME/node_logs/place_flight.json" > "$dest/flight.json.gz"
exit 0
"""
COLS = ["flight", "gps", "lens_m", "behind_m", "n", "ended", "lasted_s", "end", "mean_m", "sd_m", "nearest_m", "nearest_any_m", "in_band_pct", "far_pct",
        "near_pct", "under_1m_pct", "seen_pct", "wrong_s", "from_feet_pct", "range_err_m", "range_sd_m", "close_frames", "close_err_m",
        "close_over_95_m", "close_over_worst_m", "lens_mean_m", "lens_min_m", "lens_max_m", "heading_err_start_max_deg",
        "heading_err_mean_deg", "flow_estimates", "flow_err_m_s", "flow_scale", "node_crashed"]


def fly_one(name, flight, build, args, tilt, world, secs):
    """The job the guard runs: one flight, then its record copied here."""
    r = wsl(FLY, name, flight, build, args, tilt, world, secs, timeout=1500)
    dest = SAVE / name / (flight + ".part")
    shutil.rmtree(dest, ignore_errors=True)
    k = wsl(KEEP, name, mnt(dest.parent) + "/" + dest.name, timeout=300)
    if r.returncode or k.returncode:
        print(f"{flight}: exit {r.returncode}/{k.returncode} {k.stdout.decode(errors='replace')[:200]}")
        return 4
    return 0


def score(name, flight):
    part = SAVE / name / (flight + ".part")
    _p, mode, lens, dist, n = flight.split("_")
    tmp = part / "flight.json"
    if (part / "flight.json.gz").exists():
        tmp.write_bytes(gzip.decompress((part / "flight.json.gz").read_bytes()))
    r = subprocess.run([sys.executable, "-I", str(REPO / "tools/audit/follow_place_score.py"), str(part), str(int(dist) / 100), str(tmp)],
                       capture_output=True, text=True)
    tmp.unlink(missing_ok=True)
    if r.returncode or not r.stdout.strip():
        print(f"{flight}: could not be scored: {r.stderr[-300:]}")
        return None
    res = json.loads(r.stdout)
    if res["end"] == "no log":
        return None
    row = dict(flight=flight, gps="on" if mode == "gps" else "off", lens_m=int(lens) / 100, behind_m=int(dist) / 100, n=n,
               ended=time.strftime("%Y-%m-%d %H:%M"), **res)
    (part / "result.json").write_text(json.dumps(row, indent=1), encoding="utf-8")
    final = SAVE / name / flight
    shutil.rmtree(final, ignore_errors=True)
    part.rename(final)
    return row


def write_csv(name):
    rows = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((SAVE / name).glob("*/result.json")) if not p.parent.name.endswith(".part")]
    RESULTS.mkdir(parents=True, exist_ok=True)
    tmp = RESULTS / (name + ".csv.new")
    with open(tmp, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, COLS, extrasaction="ignore", restval="")
        w.writeheader()
        w.writerows(rows)
    os.replace(tmp, RESULTS / (name + ".csv"))
    return rows


def run(a):
    a.args = re.sub(r"[A-Za-z]:[/\\\\]Program Files[/\\\\]Git/", "/", a.args)       # Git Bash turns /mnt/... into this
    if " " in re.sub(r"\S+=\S+", "", a.args).strip() or any("=" not in x for x in a.args.split()):
        raise SystemExit(f"settings must be key=value: {a.args}")
    a.build = "/home/user/build/" + a.build.rstrip("/").split("/")[-1]      # (a shell may have rewritten a full path)
    flights = [f"place_{m}_{p.replace('x', '_')}_{n}" for n in range(1, a.reps + 1) for p in a.places.split(",") for m in a.modes.split(",")]
    (SAVE / a.name).mkdir(parents=True, exist_ok=True)
    RESULTS.mkdir(parents=True, exist_ok=True)
    md5 = wsl('md5sum "$1/shirt_node" | cut -c1-12', a.build.replace("~", "/home/user")).stdout.decode().strip()
    if len(md5) != 12:
        raise SystemExit(f"no node at {a.build}/shirt_node in WSL")
    meta = dict(name=a.name, started=time.strftime("%Y-%m-%d %H:%M"), places=a.places, modes=a.modes, reps=a.reps, tilt_down_deg=float(a.tilt), node_args=a.args, world=a.world, secs=a.secs,
                build=a.build, node_md5=md5, leg_sha1=hashlib.sha1((REPO / "tools/chain_gazebo_leg.sh").read_bytes()).hexdigest()[:12],
                sim_conf_sha1=hashlib.sha1((REPO / "node/config/sim.conf").read_bytes()).hexdigest()[:12],
                commit=subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO, capture_output=True, text=True).stdout.strip()
                + " with uncommitted changes")
    mf = RESULTS / (a.name + ".json")
    old = json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else []
    mf.write_text(json.dumps(old + [meta], indent=1), encoding="utf-8")
    todo = [f for f in flights if not (SAVE / a.name / f / "result.json").exists()]
    print(f"{len(flights)} flights, {len(flights) - len(todo)} already saved, node {md5}", flush=True)
    for i, f in enumerate(todo):
        for attempt in range(1, 4):
            g = subprocess.run([sys.executable, "-I", str(REPO / "tools/heavy_guard.py"), "run", "--lane", "gazebo", a.name, "--",
                                sys.executable, "-I", str(Path(__file__).resolve()), "_one", a.name, f, a.build, a.args, a.tilt, a.world, str(a.secs)],
                               capture_output=True, text=True)
            row = score(a.name, f) if g.returncode == 0 else None
            if row:
                write_csv(a.name)
                print(f"{time.strftime('%H:%M')} {i + 1}/{len(todo)} {f}: {row['lasted_s']} s, {row['end']}; nearest {row.get('nearest_m')} m, "
                      f"in band {row.get('in_band_pct')}%", flush=True)
                break
            print(f"{time.strftime('%H:%M')} {f}: no result, attempt {attempt}: {g.stdout.strip()[-250:]}", flush=True)
            time.sleep(30)


def table(names):
    rows = [r for n in names for r in write_csv(n)]
    keys = sorted({(r["gps"] == "off", r["lens_m"], r["behind_m"]) for r in rows})
    f = lambda v, d=2: "-" if not v else f"{sum(v) / len(v):.{d}f}"  # noqa: E731
    print("| GPS | Lens up | Behind | Ran 100 s | Nearest, worst (mean) | In band | Too far | Too near | Mean | Feet | Close misread, mean / 95% | Flow error |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for off, h, d in keys:
        g = [r for r in rows if (r["gps"] == "off", r["lens_m"], r["behind_m"]) == (off, h, d)]
        v = lambda k: [r[k] for r in g if r.get(k) is not None]  # noqa: E731
        near = v("nearest_any_m")
        print(f"| {'off' if off else 'on'} | {h:.1f} m | {d:.2f} m | {sum(r['lasted_s'] >= 95 for r in g)} of {len(g)} | "
              f"{min(near) if near else '-'} ({f(near)}) | {f(v('in_band_pct'), 0)}% | {f(v('far_pct'), 0)}% | {f(v('near_pct'), 0)}% | {f(v('mean_m'))} | "
              f"{f(v('from_feet_pct'), 0)}% | {f(v('close_err_m'))} / {f(v('close_over_95_m'))} | {f(v('flow_err_m_s'), 3)} |")


if sys.argv[1:2] == ["_one"]:
    sys.exit(fly_one(*sys.argv[2:9]))
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
sub = ap.add_subparsers(dest="cmd", required=True)
r = sub.add_parser("run")
r.add_argument("name")
r.add_argument("--places", required=True)
r.add_argument("--modes", default="gps,nogps")
r.add_argument("--reps", type=int, default=2)
r.add_argument("--build", default="shirt_node_places5", help="folder name under ~/build in WSL")
r.add_argument("--tilt", default=str(json.loads((REPO / "sim/flight_profile.json").read_text(encoding="utf-8"))["camera_as_built"]["tilt_down_deg"]),
               help="the camera's tilt, degrees down; one name is one tilt")
r.add_argument("--args", default="range_cut_nearest=true range_cut_width_frac=0.9 range_cut_rate_m_s=1.0 range_cut_brake_gap_m=0.3 tracker_first_miss_gate_h=0.4")
r.add_argument("--world", default="shirt_follow_mpfb_textured", help="the course: this one, or sim/gazebo/course_worlds.py's")
r.add_argument("--secs", type=int, default=100, help="seconds of follow")
t = sub.add_parser("table")
t.add_argument("names", nargs="+")
a = ap.parse_args()
run(a) if a.cmd == "run" else table(a.names)
