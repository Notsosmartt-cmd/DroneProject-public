"""Searches several settings of the node together on the fast simulator (wiki problem S36).   python3 -P search.py BUILD LIB STARTS SPEC.json OUT.json

SPEC: {"ranges": {KEY: [value, ...]}, "fixed": {KEY: value}, "first": [{...}, ...] tried for certain, "n": random settings to try,
       "search": {SET: seeds}, "again": {SET: seeds}, "final": {SET: seeds}, "keep": 12, "best": 3}
Three rounds: all on "search"; the best again on "again" with other seeds; the best few and the first of "first" (how it is now) on "final", which
no search may have seen. Score: the share of good flights of each kind of set, less three times the share of walks with under 1 m over the head."""
import argparse
import json
import os
import random
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fly  # noqa: E402

build, lib, starts_dir, spec, out = sys.argv[1:6]
S, JOBS = json.load(open(spec)), int(os.environ.get("JOBS", "20"))
starts = sorted(f[:-6] for f in fly.glob.glob(starts_dir + "/*.drone"))
cases = {s: json.load(open(f"{fly.REPO}/tools/one_button/cases/{s}.json"))["cases"] for k in ("search", "again", "final") for s in S[k]}


def judge(configs, sets, seed0, top):
    jobs, marks = [], []
    for i, c in enumerate(configs):
        folder = f"{top}/{seed0}_{i}"
        os.makedirs(folder)
        a = argparse.Namespace(build=build, lib=lib, set=[f"{k}={v}" for k, v in {**S.get("fixed", {}), **c}.items()], off=[], trace=None)
        for s, n in sets.items():
            for k, case in cases[s].items():
                for seed in range(seed0, seed0 + n):
                    jobs.append((a, s, k, case, seed, random.Random(seed * 1009 + 7).choice(starts), folder))
                    marks.append(i)
    with ThreadPoolExecutor(JOBS) as pool:
        R = list(pool.map(fly.one, jobs))
    res = []
    for i, c in enumerate(configs):
        r = {"config": c, "sets": {}}
        for s in sets:
            K = [x for x, m in zip(R, marks) if m == i and x["set"] == s and "error" not in x]
            low = lambda d: sum(x.get("over_head_m") is not None and x["over_head_m"] < d for x in K)  # noqa: E731
            r["sets"][s] = {"n": len(K), "good": sum(x["ok"] for x in K) / len(K), "over1": low(1.0) / len(K), "over05": low(.5) / len(K), "touch": sum(x.get("touch", False) for x in K),
                            "near": sum(x.get("nearest_m", 9) < 1 for x in K) / len(K), "far": sum(x.get("too_far_s", 99) > 10 for x in K) / len(K), "let_go": sum(not x["still_following"] for x in K)}
        r["score"] = sum(v["good"] for v in r["sets"].values()) - 3 * sum(v["over1"] for s, v in r["sets"].items() if s.startswith("walk"))
        res.append(r)
    return res


def show(r, name=""):
    print(f"{r['score']:.3f} {name} {r['config']}")
    for s, v in r["sets"].items():
        print(f"        {s:8s} {v['n']:4d} good {v['good']:4.0%} | under 1 m over the head {v['over1']:5.1%}, 0.5 m {v['over05']:5.1%}, touch {v['touch']} | nearer than 1 m {v['near']:4.0%} | far over 10 s {v['far']:4.0%} | let go {v['let_go']}", flush=True)


R, t0 = random.Random(S.get("seed", 1)), time.time()
C = S["first"] + [{k: R.choice(v) for k, v in S["ranges"].items()} for _ in range(S["n"])]
with tempfile.TemporaryDirectory(dir="/dev/shm") as top:
    one = sorted(judge(C, S["search"], 1000, top), key=lambda r: -r["score"])
    print(f"round 1: {len(C)} settings, {time.time() - t0:.0f} s. As it is and the best five:")
    show(next(r for r in one if r["config"] == S["first"][0]), "as it is")
    for r in one[:5]:
        show(r)
    two = sorted(judge([S["first"][0]] + [r["config"] for r in one[:S["keep"]] if r["config"] != S["first"][0]], S["again"], 2000, top), key=lambda r: -r["score"])
    print(f"round 2, other seeds, {time.time() - t0:.0f} s:")
    for r in two[:5]:
        show(r)
    three = judge([S["first"][0]] + [r["config"] for r in two if r["config"] != S["first"][0]][:S["best"]], S["final"], 3000, top)
    print(f"round 3, walks no search has seen, {time.time() - t0:.0f} s:")
    for i, r in enumerate(three):
        show(r, "as it is" if i == 0 else "")
json.dump({"one": one, "two": two, "three": three}, open(out, "w"), indent=1)
