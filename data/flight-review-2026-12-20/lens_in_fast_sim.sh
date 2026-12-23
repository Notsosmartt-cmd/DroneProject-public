#!/bin/bash
# The simulated lens where the real one is (+1.0 against the Pixhawk's level), in a private copy of the fast simulator; the node is the one of build51, not a line changed.
# In WSL, through the guard (--kind background, BESIDE=1). Arms: number given to the program, and the two search settings the drone lacks (F28).
set -e
repo=/mnt/g/DroneProject; h=$HOME/fast_sim; me=$h/lens1; rm -rf "$me"; mkdir -p "$me"; cp -r $repo/tools/fast_sim "$me/sim"
node=$h/v51/node; [ -d "$node" ] || node=$h/vref51/node; echo "node: $node"
sed -i 's/MOUNT = -11.62/MOUNT = 1.0/' "$me/sim/geometry.hpp"; grep -c 'MOUNT = 1.0' "$me/sim/geometry.hpp"
bash "$me/sim/build.sh" "$node" "$h/buildlens1" 4 | tail -1
out=$h/out/lens1; rm -rf "$out"; mkdir -p "$out"
drone="--set find_again_s=0 --set escape_unseen_s=0"
arm() { echo "== $1"; n=$1; b=$2; shift 2; LIBRARY=torso2 bash $repo/tools/fast_sim/on_pc.sh fly $b --n 10 line21 walk41 low20 "$@" --trace "$out/$n" --quiet | grep -E "good|ERROR"; }
arm as_designed 51
arm as_designed_drone_search 51 $drone
arm today lens1 $drone
arm today_30s lens1
arm number_right_drone_search lens1 --set camera_pitch_deg=1.0 $drone
arm number_right lens1 --set camera_pitch_deg=1.0
python3 - "$out" <<'PY'
import csv,glob,os,statistics as s,sys
for a in ("as_designed","as_designed_drone_search","today","today_30s","number_right_drone_search","number_right"):
    H=[];D=[];n=0;low=[]
    for f in glob.glob(sys.argv[1]+"/"+a+"/**/*",recursive=True):
        if not os.path.isfile(f): continue
        try: R=list(csv.DictReader(open(f)))
        except Exception: continue
        if not R or "height" not in R[0]: continue
        n+=1; t0=float(R[0]["t"]); R=[r for r in R if float(r["t"])>t0+20]; h=[float(r["height"]) for r in R]; H+=h; D+=[float(r["distance"]) for r in R]
    q=lambda v,p:sorted(v)[int(p*(len(v)-1))]
    if H: print("%-26s %d flights: true height middle %.2f (10%% %.2f, 90%% %.2f), distance %.2f (10%% %.2f, 90%% %.2f), in 1.8-3.2 m %.0f%%, lens under 1.8 m %.0f%%"%(a,n,s.median(H),q(H,.1),q(H,.9),s.median(D),q(D,.1),q(D,.9),100*sum(1.8<x<3.2 for x in D)/len(D),100*sum(x<1.8 for x in H)/len(H)))
PY
