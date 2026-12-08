"""Audit check (2026-12-08), second part of sim_recheck.py: the worst centring error under three window rules (every
tracked sample, from the first sample within 0.4, from the first within 0.25 with no re-opening), what precedes each
excursion, the Pi's frame rate over each whole log, gaps still open when a log ends, and the replay time base.

    python3 -I tools/audit/sim_recheck2.py [LOG_DIR]     (in WSL; LOG_DIR defaults to ~/node_logs)
"""
import csv
import os
import statistics
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))   # tools/, for score_vision
import score_vision as sv  # noqa: E402
sys.path.insert(0, HERE)
from sim_recheck import LOGS, SETS, TARGET, CROSSER, W, pct  # noqa: E402


def lock_fig(f):
    if f["locked"] < 0:
        return None
    t = next((x for x in f["tracks"] if x["id"] == f["locked"]), None)
    if not (t and t["matched"]):
        return "unseen"
    return sv.figure_of(t["box"], f["truth"]) or "nothing"


def rules(base):
    """Worst |error_x| under three window rules; rows over 0.4 before and after the first lock-on."""
    rows = sv.node_rows(os.path.join(LOGS, base + ".csv"))
    active = [r for r in rows if r["state"] in ("tracking", "lost", "holding", "stopped")]
    if not active:
        return None
    tr = [(float(r["t_s"]), abs(float(r["error_x"]))) for r in active if r["state"] == "tracking"]
    first04 = next((i for i, (_, e) in enumerate(tr) if e <= 0.4), None)
    first025 = next((i for i, (_, e) in enumerate(tr) if e <= 0.25), None)
    strict = max(e for _, e in tr)
    p5_strict = max(e for _, e in tr[first04:]) if first04 is not None else float("nan")
    p5_rule = max(e for _, e in tr[first025:]) if first025 is not None else float("nan")
    over_after = [(t, e) for t, e in tr[first025:] if e > 0.4] if first025 is not None else []
    # group excursions
    exc, cur = [], None
    for t, e in over_after:
        if cur and t - cur[1] < 0.3:
            cur[1] = t
            cur[2] = max(cur[2], e)
        else:
            cur = [t, t, e]
            exc.append(cur)
    return dict(strict=strict, p5_strict=p5_strict, p5_rule=p5_rule, n_over_after=len(over_after), excursions=exc,
                t0=float(active[0]["t_s"]), rows=active)


def main():
    print("== worst |error_x| by window rule (tracking rows): all Offboard / from first <=0.4 / from first <=0.25 (phase 5 rule) / scorer")
    for name, runs in SETS.items():
        ok_p5 = n = 0
        print("--", name)
        for base in runs:
            r = rules(base)
            if r is None:
                print(f"   {os.path.basename(base)}: never in Offboard")
                continue
            n += 1
            ok_p5 += r["p5_rule"] <= 0.4
            ex = "; ".join(f"t+{a - r['t0']:.1f}..{b - r['t0']:.1f} s peak {m:.2f}" for a, b, m in r["excursions"])
            print(f"   {os.path.basename(base)}: {r['strict']:.3f} / {r['p5_strict']:.3f} / {r['p5_rule']:.3f} | rows > 0.4 after first lock-on: {r['n_over_after']} [{ex}]")
        print(f"   => runs with every tracked sample <= 0.4 after the first lock-on (phase 5 rule, no re-opening): {ok_p5} of {n}")

    print("\n== what precedes each excursion (state history in the 6 s before), P8 set and P6 set b")
    for key in ("P8 Pi in loop set c (claimed 10/10)", "P6 colour set b (claimed 10/10)"):
        for base in SETS[key]:
            r = rules(base)
            for a, b, m in r["excursions"]:
                prev = [x for x in r["rows"] if a - 6.0 <= float(x["t_s"]) < a]
                states, last = [], None
                for x in prev:
                    if x["state"] != last:
                        states.append(f"{x['state']}@{float(x['t_s']) - a:+.1f}")
                        last = x["state"]
                print(f"   {os.path.basename(base)} peak {m:.2f} lasting {b - a:.2f} s: {' '.join(states)}")

    print("\n== Pi frame rate over each whole vision log (P8 set c)")
    fps_all = []
    for base in SETS["P8 Pi in loop set c (claimed 10/10)"]:
        fr = sv.load_vision(os.path.join(LOGS, base + "_vision.csv"))
        fps = (len(fr) - 1) / (fr[-1]["rx"] - fr[0]["rx"])
        fps_all.append(fps)
        print(f"   {os.path.basename(base)}: {len(fr)} frames in {fr[-1]['rx'] - fr[0]['rx']:.1f} s = {fps:.2f} frames/s; detector median {statistics.median(f['detect_ms'] for f in fr):.1f} ms")
    print(f"   range {min(fps_all):.2f}-{max(fps_all):.2f}, mean {statistics.mean(fps_all):.2f}")

    print("\n== hides whose end is missing from the log (P8 set c) and the scorer's unclosed gaps (all sets)")
    for name, runs in SETS.items():
        unclosed = 0
        detail = []
        for base in runs:
            rows = sv.node_rows(os.path.join(LOGS, base + ".csv"))
            active = [r for r in rows if r["state"] in ("tracking", "lost", "holding", "stopped")]
            if not active:
                continue
            t0 = float(active[0]["t_s"])
            fr = [f for f in sv.load_vision(os.path.join(LOGS, base + "_vision.csv")) if f["t"] >= t0]
            lf = [lock_fig(f) for f in fr]
            first = next((i for i, x in enumerate(lf) if x == TARGET), None)
            if first is None:
                continue
            last_t = max(i for i, x in enumerate(lf) if x == TARGET)
            if last_t < len(fr) - 1:
                unclosed += 1
                tb = fr[-1]["truth"].get(TARGET)
                detail.append(f"{os.path.basename(base)}: last {fr[-1]['t'] - fr[last_t]['t']:.2f} s of the log not on the target "
                              f"(final node state {active[-1]['state']}, target visible at end {tb['visible'] if tb else '?'})")
        print(f"   {name}: {unclosed} runs end inside a gap the scorer never counts")
        for d in detail:
            print("      " + d)

    print("\n== the one gap of 3.0 s in a passing run (run_20261205_134712)")
    base = "run_20261205_134712"
    rows = sv.node_rows(os.path.join(LOGS, base + ".csv"))
    active = [r for r in rows if r["state"] in ("tracking", "lost", "holding", "stopped")]
    t0 = float(active[0]["t_s"])
    fr = [f for f in sv.load_vision(os.path.join(LOGS, base + "_vision.csv")) if f["t"] >= t0]
    lf = [lock_fig(f) for f in fr]
    first = next(i for i, x in enumerate(lf) if x == TARGET)
    g0 = None
    for i in range(first, len(fr)):
        if lf[i] != TARGET and g0 is None:
            g0 = i
        elif lf[i] == TARGET and g0 is not None:
            d = fr[i]["t"] - fr[g0]["t"]
            if d >= 2.9:
                kinds = {}
                for k in range(g0, i):
                    kinds[str(lf[k])] = kinds.get(str(lf[k]), 0) + 1
                vis = sum(1 for k in range(g0, i) if fr[k]["truth"][TARGET]["visible"])
                st = [r["state"] for r in active if fr[g0]["t"] <= float(r["t_s"]) <= fr[i]["t"]]
                seq, last = [], None
                for s in st:
                    if s != last:
                        seq.append(s)
                        last = s
                ev = [f"{fr[k]['t'] - fr[g0]['t']:.2f}:{fr[k]['event']}" for k in range(g0, i + 1) if fr[k]["event"]]
                print(f"   gap {d:.2f} s from t+{fr[g0]['t'] - t0:.1f}: locked-figure counts {kinds}; target visible (truth) in {vis} of {i - g0} frames; node states {seq}; events {ev}")
            g0 = None

    print("\n== replay time base: recorded frames against real time (the two clips used by compare_detectors)")
    for base in ("run_20261206_144515", "run_20261206_144739"):
        p = os.path.join(LOGS, base + "_vision.csv")
        with open(p, newline="") as f:
            rr = [r for r in csv.DictReader(f) if r["rec_index"] not in ("", "-1")]
        n = len(rr)
        real = float(rr[-1]["rx_s"]) - float(rr[0]["rx_s"])
        sim = float(rr[-1]["stamp_s"]) - float(rr[0]["stamp_s"])
        d = [float(b["rx_s"]) - float(a["rx_s"]) for a, b in zip(rr, rr[1:])]
        print(f"   {base}: {n} recorded frames; real time {real:.1f} s, sim time {sim:.1f} s, video time at 30 fps {n / 30:.1f} s "
              f"(ratio real/video {real / (n / 30):.3f}); frame gaps median {1000 * pct(d, 0.5):.0f} ms, p99 {1000 * pct(d, 0.99):.0f} ms, max {1000 * max(d):.0f} ms")


if __name__ == "__main__":
    main()
