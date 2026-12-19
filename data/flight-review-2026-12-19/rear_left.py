"""How often was each motor ordered to nearly full while the drone leaned or turned left? All flights of December 2026 (wiki H17). python rear_left.py ROOT"""
import glob,os,re,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from compare import ld
R=sys.argv[1]
def one(f):
    try: g,tm,c,ta,Ro,P,Y,tw,W,tp,z=ld(f)
    except Exception: return None
    s=g["vehicle_status"]; import pyulog
    t0=float(pyulog.ULog(f,["vehicle_status"]).start_timestamp); ar=np.interp(tm,(s["timestamp"]-t0)/1e6,(s["arming_state"]==2)*1.)>.5; kill=[e.timestamp for e in pyulog.ULog(f,["vehicle_status"]).logged_messages if "Kill engaged" in e.message]; end=(kill[0]-t0)/1e6 if kill else tm[-1]
    k=ar&(tm<end)&(c.mean(0)>.2)
    if k.sum()<5: return None
    dt=.1; y=np.degrees(np.interp(tm,tw,W[2])); return f,[(c[i][k]>.95).sum()*dt for i in range(4)],k.sum()*dt,[float(np.median(y[k&(c[i]>.95)])) if (k&(c[i]>.95)).sum()>2 else np.nan for i in range(4)],float(np.median(c[:,k&(abs(np.interp(tm,ta,Ro))<10)][1]/np.maximum(c[:,k&(abs(np.interp(tm,ta,Ro))<10)].mean(0),.05))) if (k&(abs(np.interp(tm,ta,Ro))<10)).sum() else np.nan
if __name__=="__main__":
    fs=[x for x in glob.glob(R+"/data/first-flight-review/log_*.ulg")+glob.glob(R+"/data/flight-review-2026-12-1*/**/log_*.ulg",recursive=True) if "gazebo" not in x]+sorted(glob.glob(R+"/sim/flights/real/field_2026-12-19_*/flight.ulg"))
    with ProcessPoolExecutor(8) as ex: Q=[q for q in ex.map(one,fs) if q]
    n=lambda f:(int(re.search(r"log_(\d+)",f)[1]) if "log_" in os.path.basename(f) else 99)
    Q.sort(key=lambda q:n(q[0])); print("flight | seconds at over 95% order: front right, rear left, front left, rear right | turning then, deg/s (minus = left)"); T=np.zeros(4)
    for f,a,t,y,r in Q:
        T+=a
        if max(a)>.25: print("%-8s of %4.1f s | %s | %s"%(("log %d"%n(f)) if n(f)<99 else f.replace("\\","/").split("_")[-1].split("/")[0],t," ".join("%4.1f"%x for x in a)," ".join("   -" if np.isnan(x) else "%+4.0f"%x for x in y)))
    print("all",len(Q),"flights, seconds:",T.round(1))
