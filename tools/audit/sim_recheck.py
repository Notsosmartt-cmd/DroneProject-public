"""Audit check (2026-12-08): recompute the phase 6-8 simulation claims of docs/SIM_SETUP.md from the raw node and vision
logs. Uses only the parsers of tools/score_vision.py; every measure below is computed here. Read-only.

    python3 -I tools/audit/sim_recheck.py [LOG_DIR]      (in WSL; LOG_DIR defaults to ~/node_logs)

LOG_DIR holds run_<date>_<time>.csv and _vision.csv, with the Pi runs under pi/. Per run: the scorer's verdict, the
worst centring error over every tracked sample (the scorer leaves out samples after each gap until the error is back
within 0.25), the true target's offset, latency, frame rate, hides, crossings and back views. The run lists in SETS
are the sets the docs quote. Output of the first run: sim/flights/audit/recheck_out_2026-12-08.txt (git-ignored).
"""
import csv
import os
import statistics
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))   # tools/, for score_vision
import score_vision as sv  # noqa: E402

LOGS = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/node_logs")
TARGET, CROSSER = "target_blue", "crosser_green"
W = 1280.0

SETS = {
    "P6 colour set b (claimed 10/10)": ["run_20261205_%s" % s for s in (
        "132558", "132825", "133043", "133301", "133518", "133735", "133952", "134209", "134426", "134712")],
    "P6 truth (claimed 12/12 backs)": ["run_20261205_%s" % s for s in ("134945", "135200", "135715")],
    "P7 float at Pi speed (claimed 5/5)": ["run_20261206_%s" % s for s in ("143310", "143526", "143739", "143953", "144207")],
    "P8 Pi in loop set c (claimed 10/10)": ["pi/run_20261206_%s" % s for s in (
        "160056", "160328", "160540", "160820", "161059", "161340", "161618", "161900", "162138", "162419")],
    "P6 regress colour b + extra (claimed 10/10)": ["run_20261206_%s" % s for s in (
        "165909", "170137", "170422", "170657", "170944", "171200", "171415", "171632", "171708", "171923", "172152")],
    "P6 regress truth (claimed 12/12)": ["run_20261206_%s" % s for s in ("164954", "165235", "165514")],
}


def pct(v, p):
    v = sorted(v)
    if not v:
        return float("nan")
    k = (len(v) - 1) * p
    lo = int(k)
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (k - lo)


def analyse(base):
    node_csv = os.path.join(LOGS, base + ".csv")
    rows = sv.node_rows(node_csv)
    active = [r for r in rows if r["state"] in ("tracking", "lost", "holding", "stopped")]
    out = dict(run=os.path.basename(base))
    if not active:
        out["never"] = True
        return out
    try:
        tool = sv.score_run(node_csv, TARGET, 0.25, 0.4, 120.0)
    except Exception as e:  # noqa: BLE001
        tool = dict(ok=False, why="scorer error %r" % e)
    out["tool"] = tool
    t0 = float(active[0]["t_s"])
    t1 = float(active[-1]["t_s"])
    out["offboard_s"] = t1 - t0
    n = len(active)
    out["share"] = {s: sum(1 for r in active if r["state"] == s) / n for s in ("tracking", "lost", "holding", "stopped")}
    tr = [r for r in active if r["state"] == "tracking"]
    ex_all = [abs(float(r["error_x"])) for r in tr]
    out["strict_worst"] = max(ex_all) if ex_all else float("nan")
    out["strict_over"] = sum(e > 0.4 for e in ex_all)
    # samples the scorer leaves out (before lock-on, and "settling" after gaps of 1 s or more)
    lock_i = next((i for i, r in enumerate(active) if r["state"] == "tracking" and abs(float(r["error_x"])) <= 0.25), None)
    excl, excl_max, settling, last_seen = 0, 0.0, False, None
    if lock_i is not None:
        for r in active[:lock_i]:
            if r["state"] == "tracking":
                excl += 1
                excl_max = max(excl_max, abs(float(r["error_x"])))
        for r in active[lock_i:]:
            if r["state"] != "tracking":
                continue
            t = float(r["t_s"])
            if last_seen is not None and t - last_seen >= 1.0:
                settling = True
            last_seen = t
            e = abs(float(r["error_x"]))
            if settling and e <= 0.25:
                settling = False
            if settling:
                excl += 1
                excl_max = max(excl_max, e)
    out["excluded"] = excl
    out["excluded_max"] = excl_max
    # the true target's offset, all Offboard rows (what the written pass mark is about)
    te = [(float(r["t_s"]), abs((float(r["true_px"]) - W / 2) / (W / 2))) for r in active if r["true_px"] not in ("", None)]
    out["true_n"] = len(te)
    if te:
        out["true_in"] = sum(e <= 0.4 for _, e in te) / len(te)
        out["true_worst"] = max(e for _, e in te)
        longest, start = 0.0, None
        for t, e in te + [(te[-1][0], 0.0)]:
            if e > 0.4 and start is None:
                start = t
            elif e <= 0.4 and start is not None:
                longest = max(longest, t - start)
                start = None
        out["true_out_longest_s"] = longest
        out["true_out_s"] = sum(e > 0.4 for _, e in te) * 0.05
    lat = [(float(r["command_sent_s"]) - float(r["capture_s"])) * 1000 for r in tr if r["command_sent_s"] and r["capture_s"]]
    out["lat50"], out["lat95"] = pct(lat, 0.5), pct(lat, 0.95)

    frames = [f for f in sv.load_vision(os.path.join(LOGS, base + "_vision.csv")) if f["t"] >= t0]
    out["frames"] = len(frames)
    if len(frames) < 3:
        return out
    out["fps"] = (len(frames) - 1) / (frames[-1]["t"] - frames[0]["t"])
    gaps_t = [b["rx"] - a["rx"] for a, b in zip(frames, frames[1:])]
    out["period50"], out["period95"], out["period_max"] = pct(gaps_t, 0.5) * 1000, pct(gaps_t, 0.95) * 1000, max(gaps_t) * 1000
    out["det50"] = statistics.median(f["detect_ms"] for f in frames)
    res = [(f["t"] - f["rx"]) * 1000 for f in frames]
    out["res50"], out["res95"] = pct(res, 0.5), pct(res, 0.95)

    def fig(f):
        if f["locked"] < 0:
            return None
        t = next((x for x in f["tracks"] if x["id"] == f["locked"]), None)
        if not (t and t["matched"]):
            return "unseen"
        return sv.figure_of(t["box"], f["truth"]) or "nothing"

    lf = [fig(f) for f in frames]
    out["no_truth_frames"] = sum(1 for f in frames if TARGET not in f["truth"])
    out["wrong_frames"] = sum(1 for x in lf if x == CROSSER)

    # longest time on the crosser, with and without bridging frames that have no box / no figure
    def longest(bridge):
        best, start, last = 0.0, None, None
        for f, x in zip(frames, lf):
            if x == CROSSER:
                if start is None:
                    start = f["t"]
                last = f["t"]
            elif x == TARGET or x is None or not bridge:
                if start is not None:
                    best = max(best, last - start)
                start = None
        if start is not None:
            best = max(best, last - start)
        return best
    out["crosser_longest_strict"], out["crosser_longest_bridged"] = longest(False), longest(True)

    # hides by the world box: truth says not visible while the true box is inside the picture
    def hidden(f):
        tb = f["truth"].get(TARGET)
        if not tb or tb["visible"]:
            return False
        cx = (tb["box"][0] + tb["box"][2]) / 2
        return 0 <= cx < W
    hides, i = [], 0
    while i < len(frames):
        if hidden(frames[i]):
            j = i
            while j + 1 < len(frames) and (hidden(frames[j + 1]) or (j + 2 < len(frames) and hidden(frames[j + 2]))):
                j += 1
            before = next((frames[k]["t"] for k in range(i - 1, -1, -1) if lf[k] == TARGET), None)
            after = next((frames[k]["t"] for k in range(i, len(frames)) if lf[k] == TARGET and k > j - 0), None)
            hides.append(dict(truth_s=frames[j]["t"] - frames[i]["t"],
                              unseen_s=(after - before) if (before is not None and after is not None) else None,
                              open=after is None, before=before is None))
            i = j + 1
        else:
            i += 1
    out["hides"] = hides

    # crossings (the scorer's rule) and how many fall in a back view
    crossings, back_cross, inside, open_end = 0, 0, False, 0
    for f in frames:
        tb = f["truth"].get(TARGET)
        ob = f["truth"].get(CROSSER)
        over = bool(tb and ob) and sv.boxes_iou(tb["box"], ob["box"]) > 0.05 and tb["visible"] and ob["visible"]
        if over and not inside:
            crossings += 1
            inside = True
            was_back = tb["facing"] > 110
            back_cross += was_back
        elif not over and inside:
            inside = False
    open_end = int(inside)
    out["crossings"], out["back_crossings"], out["crossing_open_at_end"] = crossings, back_cross, open_end
    # the crosser's facing angle while it overlaps the target
    cf = [f["truth"][CROSSER]["facing"] for f in frames if TARGET in f["truth"] and CROSSER in f["truth"]
          and sv.boxes_iou(f["truth"][TARGET]["box"], f["truth"][CROSSER]["box"]) > 0.05]
    out["crosser_facing_in_crossing"] = (min(cf), statistics.median(cf), max(cf)) if cf else None
    allcf = [f["truth"][CROSSER]["facing"] for f in frames if CROSSER in f["truth"] and f["truth"][CROSSER]["visible"]]
    out["crosser_front_share"] = sum(a <= 60 for a in allcf) / len(allcf) if allcf else float("nan")

    # back views: length, and what the lock was on, frame by frame
    backs, start = [], None
    for k, f in enumerate(frames + [None]):
        b = f is not None and TARGET in f["truth"] and f["truth"][TARGET]["facing"] > 110
        if b and start is None:
            start = k
        elif not b and start is not None:
            seg = range(start, k)
            dur = frames[k - 1]["t"] - frames[start]["t"]
            if dur >= 8.0:
                ids = {frames[m]["locked"] for m in seg}
                backs.append(dict(dur=dur, ids=len(ids), on_target=sum(lf[m] == TARGET for m in seg) / len(seg),
                                  on_crosser=sum(lf[m] == CROSSER for m in seg) / len(seg),
                                  unlocked=sum(lf[m] is None for m in seg) / len(seg),
                                  truncated=(start == 0 or f is None)))
            start = None
    out["backs"] = backs

    # truth against the detector's box: bias and time offset (slope of dx against the true box's image speed)
    dxs, dys, hr, pts = [], [], [], []
    prev = None
    for f, x in zip(frames, lf):
        if x == TARGET and f["truth"][TARGET]["covered"] == 0 and f["truth"][TARGET]["visible"]:
            t = next(q for q in f["tracks"] if q["id"] == f["locked"])
            tb = f["truth"][TARGET]["box"]
            dx = (t["box"][0] + t["box"][2] - tb[0] - tb[2]) / 2
            dy = (t["box"][1] + t["box"][3] - tb[1] - tb[3]) / 2
            dxs.append(dx)
            dys.append(dy)
            hr.append((t["box"][3] - t["box"][1]) / max(1.0, tb[3] - tb[1]))
            cx = (tb[0] + tb[2]) / 2
            if prev and 0 < f["stamp"] - prev[0] < 0.25:
                pts.append(((cx - prev[1]) / (f["stamp"] - prev[0]), dx))
            prev = (f["stamp"], cx)
        else:
            prev = None
    if len(pts) > 50:
        mx, my = statistics.mean(p[0] for p in pts), statistics.mean(p[1] for p in pts)
        sxx = sum((p[0] - mx) ** 2 for p in pts)
        out["lag_s"] = sum((p[0] - mx) * (p[1] - my) for p in pts) / sxx if sxx else float("nan")
        out["speed_sd"] = (sxx / len(pts)) ** 0.5
    out["dx"], out["dy"], out["hratio"] = (statistics.mean(dxs), statistics.mean(dys), statistics.median(hr)) if dxs else (None, None, None)
    out["stamp0"] = frames[0]["stamp"]
    return out


def main():
    for name, runs in SETS.items():
        print("\n=====", name)
        tot = dict(hides=0, hides_lt3=0, hides_open=0, cross=0, back_cross=0, backs=0, backs_tool=0, backs_tool_held=0,
                   tool_pass=0, n=0, never=0, gaps=0, gaps_lt3=0, crossk=0)
        hide_un, hide_truth = [], []
        for base in runs:
            if not os.path.exists(os.path.join(LOGS, base + ".csv")):
                print(base, "MISSING")
                continue
            r = analyse(base)
            tot["n"] += 1
            if r.get("never"):
                tot["never"] += 1
                print(f"{r['run']}: never in Offboard")
                continue
            t = r["tool"]
            tot["tool_pass"] += bool(t.get("ok"))
            for k_src, k_dst in (("gaps", "gaps"), ("gaps_regained", "gaps_lt3"), ("crossings_kept", "crossk"),
                                 ("backs", "backs_tool"), ("backs_held", "backs_tool_held")):
                tot[k_dst] += t.get(k_src, 0)
            sh = r["share"]
            print(f"{r['run']}: tool={t.get('why')} worst(tool)={t.get('worst', float('nan')):.3f} | Offboard {r['offboard_s']:.0f} s, "
                  f"tracking {100 * sh['tracking']:.1f}% lost {100 * sh['lost']:.1f}% holding {100 * sh['holding']:.1f}% | "
                  f"strict worst |ex| {r['strict_worst']:.3f} ({r['strict_over']} rows > 0.4), scorer left out {r['excluded']} tracking rows (max {r['excluded_max']:.2f})")
            if r.get("true_n"):
                print(f"    true target offset: inside 0.4 in {100 * r['true_in']:.1f}% of Offboard rows, worst {r['true_worst']:.2f}, "
                      f"outside for {r['true_out_s']:.1f} s in all, longest stretch {r['true_out_longest_s']:.1f} s")
            if "fps" not in r:
                continue
            print(f"    latency arrival->command {r['lat50']:.0f}/{r['lat95']:.0f} ms; arrival->result {r['res50']:.0f}/{r['res95']:.0f} ms; "
                  f"{r['fps']:.2f} frames/s processed; frame period {r['period50']:.0f}/{r['period95']:.0f}/max {r['period_max']:.0f} ms; detector {r['det50']:.1f} ms")
            hs = r["hides"]
            closed = [h for h in hs if h["unseen_s"] is not None]
            tot["hides"] += len(hs)
            tot["hides_lt3"] += sum(h["unseen_s"] < 3.0 for h in closed)
            tot["hides_open"] += sum(h["unseen_s"] is None for h in hs)
            hide_un += [h["unseen_s"] for h in closed]
            hide_truth += [h["truth_s"] for h in hs]
            tot["cross"] += r["crossings"]
            tot["back_cross"] += r["back_crossings"]
            tot["backs"] += len(r["backs"])
            print(f"    hides {len(hs)} (unseen s: {', '.join('%.2f' % h['unseen_s'] if h['unseen_s'] is not None else 'open' for h in hs)}); "
                  f"crossings {r['crossings']} ({r['back_crossings']} in a back view, {r['crossing_open_at_end']} open at end); "
                  f"crosser frames {r['wrong_frames']}, longest on crosser {r['crosser_longest_strict']:.2f} s (bridged {r['crosser_longest_bridged']:.2f} s)")
            print("    backs: " + "; ".join(f"{b['dur']:.1f} s ids={b['ids']} target {100 * b['on_target']:.0f}% crosser {100 * b['on_crosser']:.0f}% unlocked {100 * b['unlocked']:.0f}%"
                                              + (" (cut)" if b["truncated"] else "") for b in r["backs"]))
            cfi = r["crosser_facing_in_crossing"]
            print(f"    crosser facing while overlapping the target: {('%.0f-%.0f deg, median %.0f' % (cfi[0], cfi[2], cfi[1])) if cfi else 'n/a'}; "
                  f"crosser within 60 deg of facing the camera in {100 * r['crosser_front_share']:.0f}% of its visible frames")
            if r["dx"] is not None:
                print(f"    box vs truth (target, uncovered): mean dx {r['dx']:+.1f} px, mean dy {r['dy']:+.1f} px, height ratio {r['hratio']:.2f}, "
                      f"time offset {1000 * r.get('lag_s', float('nan')):+.0f} ms (image speed sd {r.get('speed_sd', 0):.0f} px/s), sim time at start {r['stamp0']:.0f} s, "
                      f"frames without truth {r['no_truth_frames']}")
        print(f"SET: runs {tot['n']} (never in Offboard {tot['never']}), tool passes {tot['tool_pass']}; tool gaps <3 s {tot['gaps_lt3']}/{tot['gaps']}; "
              f"tool crossings kept {tot['crossk']}/{tot['cross']}; tool backs held {tot['backs_tool_held']}/{tot['backs_tool']}")
        if hide_un:
            print(f"     box hides {tot['hides']}: re-found < 3 s {tot['hides_lt3']}, never re-found before the log ended {tot['hides_open']}; "
                  f"unseen median {statistics.median(hide_un):.2f} s, longest {max(hide_un):.2f} s; truth-hidden time median {statistics.median(hide_truth):.2f} s, max {max(hide_truth):.2f} s")
        print(f"     crossings {tot['cross']}, of which in a back view {tot['back_cross']}")


if __name__ == "__main__":
    main()
