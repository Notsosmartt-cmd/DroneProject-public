#!/bin/bash
# Does the fast simulator show what the real follow did when the node is told a lens angle 12.1 degrees too far down? The simulated lens stays as it is.
# In WSL, through the guard (--kind background, BESIDE=1). Two arms, the same seeds: right (-11.62) and wrong (-23.74). No code changed.
set -e
repo=/mnt/g/DroneProject; out=$HOME/fast_sim/out/angle_20261220; rm -rf "$out"; mkdir -p "$out"
for a in right:-11.62 wrong:-23.74; do
    LIBRARY=torso2 bash $repo/tools/fast_sim/on_pc.sh fly 51 --n 6 line21 walk41 --set camera_pitch_deg=${a#*:} --trace "$out/${a%%:*}" --quiet
done
python3 - "$out" <<'PY'
import csv,glob,statistics as s,sys
for a in ("right","wrong"):
    H=[];D=[];n=0
    for f in glob.glob(sys.argv[1]+"/"+a+"/**/*",recursive=True):
        try: R=list(csv.DictReader(open(f)))
        except Exception: continue
        if not R or "height" not in R[0]: continue
        n+=1; R=[r for r in R if float(r["t"])>float(R[0]["t"])+20]; H+=[float(r["height"]) for r in R]; D+=[float(r["distance"]) for r in R]
    if H: q=lambda v,p:sorted(v)[int(p*(len(v)-1))]; print(a,n,"flights: true height middle %.2f (10%% %.2f, 90%% %.2f), true distance middle %.2f (10%% %.2f, 90%% %.2f), in 1.8-3.2 m %.0f%%"%(s.median(H),q(H,.1),q(H,.9),s.median(D),q(D,.1),q(D,.9),100*sum(1.8<x<3.2 for x in D)/len(D)))
PY
