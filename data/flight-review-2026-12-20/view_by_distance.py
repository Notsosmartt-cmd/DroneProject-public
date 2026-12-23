# How often the wearer is out of the picture (nobody detected) or cut by its bottom edge, by how far the drone believed them, after the fixes (flights 42, 43:
# the program's distance is right then, 0.99 of the video's); and before (40, 41: the program's distance was about 0.8 of the true one, given as true here).
import csv,numpy as np
def rows(p): return [r for r in csv.DictReader(l for l in open(p,encoding="utf-8",errors="replace") if "\0" not in l)]
B="G:/DroneProject/sim/flights/real/"
FL=[("before",B+"field_2026-12-20_follow/run_20261219_211732",62.85,156.85,1/0.8),("before",B+"field_2026-12-20_pole/run_20261219_213742",95.34,128.54,1/0.85),
    ("after",B+"field_2026-12-20_fix/run_20261219_235048",20.2,39.2,1.0),("after",B+"field_2026-12-21_fix2/run_20261220_012735",114.97,195.97,1.0),
    ("4 m",B+"field_2026-12-21_far/run_20261220_084512",45.40,167.40,1.0),("4 m",B+"field_2026-12-21_far/run_20261220_084813",17.02,100.02,1.0)]
bins=[(0,2.5),(2.5,3.0),(3.0,3.5),(3.5,4.0),(4.0,5.0),(5.0,9.0)]
for which in ("before","after","4 m"):
    D={b:[0,0,0,[]] for b in bins}
    for w,p,a,b,k in FL:
        if w!=which: continue
        R=rows(p+".csv"); V=rows(p+"_vision.csv"); rt=np.array([float(r["t_s"]) for r in R]); last=np.nan; dist=[]
        for r in R:
            try: last=float(r["follow_range_m"])
            except ValueError: pass
            dist.append(last*k)
        dist=np.array(dist); alt=np.array([float(r["alt_seen_m"]) if r["alt_seen_m"] not in("","nan") else np.nan for r in R])
        for v in V:
            t=float(v["t_s"])
            if not a<t<b: continue
            i=min(np.searchsorted(rt,t),len(rt)-1); d=dist[i]
            for lo,hi in bins:
                if lo<=d<hi:
                    e=D[(lo,hi)]; e[0]+=1; e[1]+=v["n_det"]=="0"
                    cut=any(g.split(":")[0]==v["locked_id"] and g.split(":")[5]=="1" and float(g.split(":")[2])+float(g.split(":")[4])/2>=1265 for g in filter(None,v["tracks"].split("|")))
                    e[2]+=cut; e[3].append(alt[i])
    print(which,"the fix: distance (true) | pictures | nobody detected | wearer cut by the bottom edge | height the drone held (believed)")
    for (lo,hi),(n,no,cu,al) in D.items():
        if n: print("   %.1f-%.1f m | %4d | %3.0f%% | %3.0f%% | %.1f"%(lo,hi,n,100*no/n,100*cu/n,np.nanmedian(al)))
import math
print("geometry, the lens +1 degree against the level and 33.2 degrees half view, drone level: the lowest point in view at distance d is h - d*tan(32.2 deg)")
for h in (1.7,2.0,2.3):
    print("   %.1f m up: feet in view from %.1f m; hips (0.9 m) from %.1f m; at 2.5 m the lowest point seen is %.2f m above the ground"%(h,h/math.tan(math.radians(32.2)),(h-0.9)/math.tan(math.radians(32.2)),h-2.5*math.tan(math.radians(32.2))))
