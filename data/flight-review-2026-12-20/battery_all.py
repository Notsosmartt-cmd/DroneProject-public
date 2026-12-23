# Every flight log with the motors under load: what the charge warning says as set and with a resistance per cell given (BAT1_R_INTERNAL). Uses run() of battery_settings.py.
import glob,io,contextlib,numpy as np
from pyulog import ULog
src=open("G:/DroneProject/data/flight-review-2026-12-20/battery_settings.py",encoding="utf-8").read(); ns={}; exec(src.split("data=[(f,)")[0].split("def run")[0].split("def load")[0].split("R=")[0],ns); exec("def run"+src.split("def run")[1].split("data=[(f,)")[0],ns); run=ns["run"]
seen=set(); rows=[]
for f in sorted(glob.glob("G:/DroneProject/data/**/*.ulg",recursive=True)+glob.glob("G:/DroneProject/sim/flights/real/**/*.ulg",recursive=True)):
    try: u=ULog(f,["battery_status"]); b=next(x for x in u.data_list if x.multi_id==0).data
    except Exception: continue
    t=(b["timestamp"]-b["timestamp"][0])/1e6; V,I=b["voltage_v"].astype(float),b["current_a"].astype(float); key=(round(float(t[-1]),1),round(float(V[0]),2))
    if key in seen or t[-1]<12 or np.mean(I>6)<.3 or V.min()<8: continue
    seen.add(key); out=[]
    for r in(.0002,.016,.020):
        g,o=run(t,V,I,r,3.6,4.05,1800,1,100); w=(o<.15)&(g>3); out.append("%3.0f%% %s"%(100*o[g>3].min(),"warns %3.0f s"%g[w][0] if w.any() else "no warning "))
    q=I>8; e=V[-1] if I[-1]<1.5 else np.nan; rows.append((e,f.split("/")[-1].split("\\")[-1],t[-1],V[0],np.percentile(V[q],5) if q.any() else np.nan,out))
print(len(rows),"flights, the emptiest pack at the end first: rest voltage after | before | low under load | as set | 0.016 | 0.020")
for e,n,T,v0,lo,out in sorted(rows,key=lambda x:(np.isnan(x[0]),x[0])): print("%-14s %4.0f s  %.2f | %.2f | %.2f | %s"%(n[:14],T,e,v0,lo," | ".join(out)))
