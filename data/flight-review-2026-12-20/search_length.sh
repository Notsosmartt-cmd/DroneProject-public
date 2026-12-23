#!/bin/bash
# How long to look for a lost wearer: 6 s (the drone now), 30 (the simulator), 60 (the owner's wish, 2026-12-20). The lens at its real place (buildlens1), the shirt refused as on the real clips,
# another person about in every case. In WSL, through the guard (--kind background, BESIDE=1). drone = the angle as it is on the drone, right = the angle put right.
set -e
repo=/mnt/g/DroneProject; out=$HOME/fast_sim/out/search; rm -rf "$out"; mkdir -p "$out"; export FAST_REAL=3 FAST_STAY=7 FAST_FLICKER=0.26 LIBRARY=torso2
for a in drone:-11.62 right:1.0; do for s in 0 30 60; do
    bash $repo/tools/fast_sim/on_pc.sh fly lens1 --n 16 line21 walk41 low20 --set camera_pitch_deg=${a#*:} --set find_again_s=$s --set escape_unseen_s=0 --out "$out/${a%%:*}_$s.json" --quiet > "$out/${a%%:*}_$s.txt"
done; done
bash $repo/tools/fast_sim/on_pc.sh fly lens1 --n 16 line21 walk41 low20 --set camera_pitch_deg=-11.62 --set find_again_s=60 --set escape_unseen_s=3 --out "$out/drone_60u.json" --quiet > "$out/drone_60u.txt"
python3 - "$out" <<'PY'
import collections,json,sys
print("arm | set | flights | good | follow ended early | nearer the other person at the end | touched | over a head under 0.5 m | lens under 1.2 m at the lowest")
for a in ("drone_0","drone_30","drone_60","drone_60u","right_0","right_30","right_60"):
    J=json.load(open(sys.argv[1]+"/%s.json"%a)); R=J if isinstance(J,list) else J.get("flights") or J.get("results"); by=collections.defaultdict(list)
    for r in R: by[r["set"]].append(r); by["all"].append(r)
    for k in ("line21","walk41","low20","all"):
        L=[r for r in by[k] if "error" not in r]; n=len(L); p=lambda f:"%5.1f%%"%(100*sum(bool(f(r)) for r in L)/n)
        print(a,"|",k,"|",n,"|",p(lambda r:r["ok"]),"|",p(lambda r:not r["still_following"]),"|",p(lambda r:(r.get("other_m") or 99)<(r.get("distance_m") or 0)),"|",p(lambda r:r["touch"]),"|",p(lambda r:r.get("over_head_m") is not None and r["over_head_m"]<.5),"|",p(lambda r:r["lowest_m"]<1.2))
PY
