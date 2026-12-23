# Does Gazebo with the chip's turned detector lose a wearer under the picture as often as the real drone (flight 43: 80/58/11/4% nobody detected under 2.5 / 2.5-3 / 3-3.5 / 3.5-4 m)?
# By the program's own distance (right since the angle fix), over the far* and farnow sets.
import csv,glob,numpy as np
bins=[(0,2.5),(2.5,3.0),(3.0,3.5),(3.5,4.0),(4.0,5.0),(5.0,9.0)]; real={(0,2.5):80,(2.5,3.0):58,(3.0,3.5):11,(3.5,4.0):4,(4.0,5.0):3,(5.0,9.0):1}
D={b:[0,0] for b in bins}; flights=0
for f in glob.glob("G:/DroneProject/sim/flights/takeoff/far*/*/**/run_*_vision.csv",recursive=True):
    run=f.replace("_vision.csv",".csv"); R=list(csv.DictReader(open(run))); V=list(csv.DictReader(open(f)))
    if not R or not V: continue
    flights+=1; rt=np.array([float(r["t_s"]) for r in R]); last=np.nan; dist=[]
    for r in R:
        try: last=float(r["follow_range_m"])
        except ValueError: pass
        dist.append(last)
    st=[r["state"] for r in R]
    for v in V:
        i=min(np.searchsorted(rt,float(v["t_s"])),len(rt)-1)
        if st[i] not in("tracking","lost","holding"): continue
        for b in bins:
            if b[0]<=dist[i]<b[1]: D[b][0]+=1; D[b][1]+=v["n_det"]=="0"
print(flights,"flights. distance | pictures | Gazebo nobody detected | real flight 43")
for b,(n,no) in D.items(): print("  %.1f-%.1f m | %5d | %3.0f%% | %d%%"%(b[0],b[1],n,100*no/max(n,1),real[b]))
