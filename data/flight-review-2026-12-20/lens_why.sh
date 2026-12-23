#!/bin/bash
# What goes wrong in the flights that fail with the lens at its real place and the number put right (lens_in_fast_sim.sh, the same seeds). In WSL, guard --kind background, BESIDE=1.
set -e
repo=/mnt/g/DroneProject; out=$HOME/fast_sim/out
arm() { n=$1; b=$2; shift 2; LIBRARY=torso2 bash $repo/tools/fast_sim/on_pc.sh fly $b --n 10 line21 walk41 low20 "$@" --out "$out/why_$n.json" --quiet | grep -E "good|ERROR"; }
echo designed; arm designed 51; echo right; arm right lens1 --set camera_pitch_deg=1.0; echo today; arm today lens1 --set find_again_s=0 --set escape_unseen_s=0
python3 - "$out" <<'PY'
import collections,json,statistics as s,sys
for a in ("designed","right","today"):
    J=json.load(open(sys.argv[1]+"/why_%s.json"%a)); R=J if isinstance(J,list) else J.get("flights",J.get("results",list(J.values())))
    if a=="designed": print("a flight's record:",{k:v for k,v in list(R[0].items())[:40]})
    by=collections.defaultdict(list)
    for r in R: by[str(r.get("set") or r.get("case") or "")[:6]].append(r)
    for k,L in by.items():
        num=lambda key:[r[key] for r in L if isinstance(r.get(key),(int,float)) and not isinstance(r.get(key),bool)]
        line="%s %s %d flights, good %d"%(a,k,len(L),sum(bool(r.get("ok")) for r in L))
        for key in ("lowest_m","nearest_m","too_near_s","over_head_m","far_s","lost_s"):
            v=num(key)
            if v: line+=" | %s worst %.2f, middle %.2f"%(key,(min if key in("lowest_m","nearest_m","over_head_m") else max)(v),s.median(v))
        print(line); print("    why not:",collections.Counter(str(x) for r in L if not r.get("ok") for x in (r.get("why") if isinstance(r.get("why"),list) else [r.get("why")])).most_common(6))
PY
