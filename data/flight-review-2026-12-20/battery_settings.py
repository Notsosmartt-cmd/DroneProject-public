# The Pixhawk's own charge sum (PX4 v1.18 lib/battery) done again over recorded flights, first as set to see that it repeats the log, then with other settings. Nothing is written to the Pixhawk.
import glob,numpy as np
from pyulog import ULog
R="G:/DroneProject/"; files=[R+"sim/flights/real/field_2026-12-20_follow/log_40.ulg",R+"sim/flights/real/field_2026-12-19_flew/log_39.ulg",R+"sim/flights/real/field_2026-12-19_flew/log_38.ulg"]+sorted(glob.glob(R+"data/flight-review-2026-12-1*/**/*.ulg",recursive=True))
def load(f):
    try: u=ULog(f,["battery_status"]); b=next(x for x in u.data_list if x.multi_id==0).data
    except Exception: return None
    t=(b["timestamp"]-b["timestamp"][0])/1e6; return u,b,t
def run(t,V,I,r,empty,full,cap,s0,hz,weight=3e-2):
    g=np.arange(0,t[-1],1/hz); v=np.interp(g,t,V)/3; c=np.interp(g,t,I); a=1/hz/(1/hz+1.); f=v[0]+(r(0) if callable(r) else r)*c[0]; s=s0; used=0; o=np.empty(len(g))
    for k in range(len(g)):
        f+=a*(v[k]+r*c[k]-f); sv=min(1,max(0,(f-empty)/(full-empty))); w=weight*(1-sv); s=(1-w)*s+w*sv; m=c[k]/hz/3.6; used+=m; s=max(0,s-m/cap); s=min(s,max(0,1-used/cap)); o[k]=s
    return g,o
data=[(f,)+x for f in files if (x:=load(f)) and x[2][-1]>25 and x[1]["current_a"].max()>6]; print(len(data),"flights with the motors under load")
f,u,b,t=data[0]; V,I=b["voltage_v"].astype(float),b["current_a"].astype(float); best=min(((np.mean(np.abs(np.interp(t,*run(t,V,I,.0002,3.6,4.05,1800,1,hz))-b["remaining"])),hz) for hz in(5,10,20,50,100))); print("repeats the log's own percent within %.1f points on average at %d steps a second"%(100*best[0],best[1])); hz=best[1]
Rs=[]
for f,u,b,t in data:
    V,I=b["voltage_v"].astype(float),b["current_a"].astype(float); w=[]
    for x in np.arange(0,t[-1]-.8,.2):       # fast steps of the current: the charge does not change in a second
        q=(t>=x)&(t<x+.9)
        if q.sum()>=4 and np.ptp(I[q])>5: w.append(-np.polyfit(I[q],V[q],1)[0]/3)
    run_=I>6; rest=V[0] if I[0]<2 else np.nan; end=(V[-1],I[-1]); Rs+=w
    print("%-34s %4.0f s  rest before %.2f, lowest %.2f, last %.2f V at %.1f A; counted %4.0f mAh; resistance per cell from steps %s; log said %2.0f%% at the least"%("/".join(f.split("/")[-2:])[-34:],t[-1],rest,V[run_].min() if run_.any() else np.nan,*end,b["discharged_mah"][-1],"%.4f (%d)"%(np.median(w),len(w)) if w else "-",100*b["remaining"].min()))
r=float(np.median(Rs)); print("resistance per cell, middle of all steps %.4f ohm (half %.4f to %.4f)"%(r,*np.percentile(Rs,[25,75])))
f,u,b,t=data[0]; V,I=b["voltage_v"].astype(float),b["current_a"].astype(float); k=I>8; print("whole follow flight, rest 12.35 before and 11.40 after: sag at the start %.4f, at the end %.4f per cell"%((12.35-np.median(V[(t>1.5)&(t<3)]))/3/np.median(I[(t>1.5)&(t<3)]),(11.40-np.median(V[k][-15:]))/3/np.median(I[k][-15:])))
print("what each setting would have said; warnings at 15 / 7 / 5%")
for rr in(0.0002,.012,.016,.020,.024):
    for em in(3.6,3.5):
        line=[]
        for f,u,b,t in data[:2]+sorted(data[2:],key=lambda x:x[2]["voltage_v"][-1])[:3]:
            g,o=run(t,b["voltage_v"].astype(float),b["current_a"].astype(float),rr,em,4.05,1800,1,hz); line.append("%s low %2.0f%% %s"%(f.split("/")[-1][:7],100*o[g>3].min(),"warns %.0f s"%g[(o<.15)&(g>3)][0] if ((o<.15)&(g>3)).any() else "no warning"))
        print("  R %.4f, empty %.1f V: "%(rr,em)+" | ".join(line))
