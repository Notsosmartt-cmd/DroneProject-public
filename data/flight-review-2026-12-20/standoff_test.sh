#!/bin/bash
# The owner, 2026-12-21: test following farther. Fast simulator, the lens at its real place (private copy, MOUNT 1.0, build lens2 = git 537dbd5 with the box shift),
# the angle put right (1.0), search 60 s, the shirt refused as on the real clips, another person about. Arms: standoff 2.5 / 3.0 / 3.5 / 4.0 m at 2.0 m up,
# and the drone before the fix (angle -11.62) for comparison with the real flights. Judged by the trace: held, climbs, wearer out of the picture, distance against the asked.
set -e
repo=/mnt/g/DroneProject; out=$HOME/fast_sim/out/standoff; rm -rf "$out"; mkdir -p "$out"; export LIBRARY=torso2 FAST_REAL=3 FAST_STAY=7 FAST_FLICKER=0.26
for a in before:camera_pitch_deg=-11.62 s25:follow_standoff_m=2.5 s30:follow_standoff_m=3.0 s35:follow_standoff_m=3.5 s40:follow_standoff_m=4.0; do
  n=${a%%:*}; bash $repo/tools/fast_sim/on_pc.sh fly lens2 --n 10 line21 walk41 low20 --set camera_pitch_deg=1.0 --set find_again_s=60 --set escape_unseen_s=0 --set ${a#*:} --out "$out/$n.json" --trace "$out/$n" --quiet | grep -E "ERR" || true
done
python3 - "$out" <<'PY'
import csv,glob,json,os,statistics as st,sys
o=sys.argv[1]; want={"before":2.5,"s25":2.5,"s30":3.0,"s35":3.5,"s40":4.0}
print("arm | flights | still following at the end | held (seen) | climbs a minute | wearer out of the picture | true height middle | lens under 1.8 m | true distance middle | within 0.7 m of asked | touched | under 0.5 m over a head")
for a,w in want.items():
    J=json.load(open(f"{o}/{a}.json")); R=J if isinstance(J,list) else J.get("flights") or J.get("results"); R=[r for r in R if "error" not in r]
    held=[];climb=[];out=[];H=[];D=[]
    for f in glob.glob(f"{o}/{a}/*_node.csv"):
        rows=list(csv.DictReader(open(f)));
        if not rows: continue
        S=[r for r in rows if r["state"] in("tracking","lost","holding")]
        if not S: continue
        held.append(sum(r["state"]=="tracking" for r in S)/len(S)); dur=float(S[-1]["t_s"])-float(S[0]["t_s"])
        alt=[float(r["alt_m"] or 0) for r in S]; c=sum(1 for i in range(1,len(alt)) if alt[i]-alt[i-1]>0 and alt[i]>2.9 and alt[i-1]<=2.9); climb.append(c/max(dur,1)*60)
    for f in glob.glob(f"{o}/{a}/*.csv"):
        if f.endswith(("_node.csv","_vision.csv")): continue
        T=list(csv.DictReader(open(f)))
        if not T: continue
        t0=float(T[0]["t"]); T=[x for x in T[::3] if float(x["t"])>t0+20]
        for x in T:
            H.append(float(x["height"])); D.append(float(x["distance"])); out.append(x.get("hidden","0") not in("0","","False") or x.get("cut","0") not in("0","","False"))
    q=lambda v,p:sorted(v)[int(p*(len(v)-1))]
    print("%-6s | %d | %.0f%% | %.0f%% | %.1f | %.0f%% | %.2f | %.0f%% | %.2f | %.0f%% | %.1f%% | %.1f%%"%(a,len(R),100*sum(r["still_following"] for r in R)/len(R),100*st.mean(held),st.mean(climb),100*sum(out)/len(out),q(H,.5),100*sum(h<1.8 for h in H)/len(H),q(D,.5),100*sum(abs(d-w)<.7 for d in D)/len(D),100*sum(r["touch"] for r in R)/len(R),100*sum((r.get("over_head_m") is not None and r["over_head_m"]<.5) for r in R)/len(R)))
PY
