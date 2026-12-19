"""The verdict on flown sets against their marks, one line a flight:  python -I tools/one_button/judge.py SET [SET ...]

low*: crouches and walls: never under 1.6 m, no touch, nearest 1.0 m (or 1.0 m over the head), still following at the end; the mark is 8 of 8.
others: the walking marks (takeoff_case.py, handover(): "ok"): recovery, height, clear of the head; straight line 11 of 12, turning walks 10 of 12."""
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOW = ("lowest_m", "height_m", "distance_m", "nearest_m", "over_head_m", "too_near_s", "too_far_s", "in_band_pct", "still_following", "first_seen_s", "followed_s")
for n in sys.argv[1:]:
    good = 0
    cases = json.load(open(f"{REPO}/tools/one_button/cases/{n}.json"))["cases"]
    for k in cases:
        f = f"{REPO}/sim/flights/takeoff/{n}/{k}/result.json"
        if not os.path.exists(f):
            print(k, "NO RESULT")
            continue
        r = json.load(open(f))
        h = (r.get("score") or {}).get("handover") or {}
        if n.startswith("low"):
            far = h.get("nearest_m") is not None and (h["nearest_m"] >= 1.0 or (h.get("over_head_m") or 0) >= 1.0)
            ok = bool(h.get("still_following") and not h.get("touch") and far and (h.get("lowest_m") or 0) >= 1.6)
        else:
            ok = bool(h.get("ok"))
        good += ok
        print(k, "OK " if ok else "NOT", {x: h.get(x) for x in SHOW}, r.get("error", ""))
    print(n, good, "of", len(cases))
