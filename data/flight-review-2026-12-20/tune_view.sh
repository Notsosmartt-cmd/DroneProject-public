#!/bin/bash
# The angle put right (+1.0) with the lens where it really is, search 60 s, the shirt refused as on the real clips, another person about: which distance and height suit the real view?
# buildlens2 (git 537dbd5). Args: arms as NAME:key=value,key=value. In WSL, guard --kind background, BESIDE=1.
set -e
repo=/mnt/g/DroneProject; out=$HOME/fast_sim/out/tune; mkdir -p "$out"; export LIBRARY=torso2; n=${N:-10}; [ -n "${EASY:-}" ] || export FAST_REAL=3 FAST_STAY=7 FAST_FLICKER=0.26
names=""
for a in "$@"; do name=${a%%:*}; names="$names $a"; s=""; for kv in $(echo "${a#*:}" | tr , ' '); do s="$s --set $kv"; done; rm -rf "$out/$name" "$out/$name.json"
    bash $repo/tools/fast_sim/on_pc.sh fly ${BUILD:-lens2} --n $n ${SETS:-line21 walk41 low20} --set camera_pitch_deg=1.0 --set find_again_s=60 --set escape_unseen_s=0 $s --out "$out/$name.json" --trace "$out/$name" --quiet > "$out/$name.txt"; grep ERR "$out/$name.txt" || true; done
python3 - "$out" $names <<'PY'
import collections,csv,glob,json,statistics as st,sys
print("%-22s %-7s %4s | good | held | touched | <0.5 m over a head | nearest <1 m beside | height mid (10%%) | lens<1.7 | distance mid (90%%) | within 0.7 of asked | ended nearer other"%("arm","set","n"))
for a in sys.argv[2:]:
    name=a.split(":")[0]; kv=dict(x.split("=") for x in a.split(":",1)[1].split(",") if "=" in x); want=float(kv.get("follow_standoff_m",2.5)); J=json.load(open(f"{sys.argv[1]}/{name}.json")); R=J if isinstance(J,list) else J.get("flights") or J.get("results"); by=collections.defaultdict(list); H=collections.defaultdict(list); D=collections.defaultdict(list)
    for r in R:
        if "error" not in r: by[r["set"]].append(r); by["all"].append(r)
    for f in glob.glob(f"{sys.argv[1]}/{name}/*.csv"):
        b=f.split("/")[-1]
        if b.endswith(("_node.csv","_vision.csv")): continue
        T=list(csv.DictReader(open(f)))
        if not T: continue
        t0=float(T[0]["t"]); T=T[::5]
        for x in T:
            if float(x["t"])>t0+20:
                for k in (b.split("_")[0],"all"): H[k].append(float(x["height"])); D[k].append(float(x["distance"]))
    q=lambda v,p:sorted(v)[int(p*(len(v)-1))]
    for k in ("line21","walk41","low20","all"):
        L=by[k]; m=len(L); p=lambda f:"%5.1f%%"%(100*sum(bool(f(r)) for r in L)/m)
        if m: print("%-22s %-7s %4d | %s | %s | %s | %s | %s | %.2f (%.2f) | %4.1f%% | %.2f (%.2f) | %4.0f%% | %s"%(name,k,m,p(lambda r:r["ok"]),p(lambda r:r["still_following"]),p(lambda r:r["touch"]),p(lambda r:r.get("over_head_m") is not None and r["over_head_m"]<.5),p(lambda r:r["nearest_m"]<1 and not (r.get("over_head_m") or 0)>=1),q(H[k],.5),q(H[k],.1),100*sum(x<1.7 for x in H[k])/len(H[k]),q(D[k],.5),q(D[k],.9),100*sum(abs(x-want)<.7 for x in D[k])/len(D[k]),p(lambda r:(r.get("other_m") or 99)<(r.get("distance_m") or 0))))
PY
rm -rf "$out"/*/
