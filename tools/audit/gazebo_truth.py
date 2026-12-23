"""Gazebo flights: the true distance and bearing beside what the program believed, turn by turn, into ~/fast_sim/gz_truth2.pkl (findings 270, 271)."""
import csv,glob,json,math,os,pickle,re,sys
REPO=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
sys.path.insert(0,REPO+"/tools/one_button")
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
import numpy as np
F=REPO+"/sim/flights/takeoff/"
f=lambda x: float(x) if x not in ("",None) else np.nan
def one(job):
    import takeoff_case as tc
    from pyulog import ULog
    s,k=job; d=F+s+"/"+k; res=json.load(open(d+"/result.json")); h=(res.get("score") or {}).get("handover") or {}
    if not h.get("followed_s"): return None
    u=ULog(d+"/flight.ulg",["vehicle_status","vehicle_local_position_groundtruth","vehicle_attitude_groundtruth"]); get=lambda n: next(x.data for x in u.data_list if x.name==n)
    st,g,q=get("vehicle_status"),get("vehicle_local_position_groundtruth"),get("vehicle_attitude_groundtruth"); tg=g["timestamp"]/1e6; a=st["timestamp"][np.where(st["nav_state"]==14)[0][0]]/1e6
    txt=open(d+"/node.txt",errors="replace").read(); t0=float(re.search(r"\[ *([\d.]+)\].*tracking engaged",txt)[1]); off=a-t0
    w=tc.where(res["case"]["person"],tg) if hasattr(tc,"where") else None
    run=[x for x in glob.glob(d+"/run_*.csv") if "_vision" not in x and "_gf" not in x][0]; R=[r for r in csv.DictReader(open(run)) if r["state"] in("tracking","lost","holding")]
    t=np.array([f(r["t_s"]) for r in R])+off; gx,gy=g["x"]-g["x"][0],g["y"]-g["y"][0]; wx,wy=np.interp(t,tg,w[0]),np.interp(t,tg,w[1]); x,y=np.interp(t,tg,gx),np.interp(t,tg,gy)
    yaw=np.unwrap(np.arctan2(2*(q["q[0]"]*q["q[3]"]+q["q[1]"]*q["q[2]"]),1-2*(q["q[2]"]**2+q["q[3]"]**2))); ya=np.interp(t,q["timestamp"]/1e6,yaw)
    dt=np.gradient(t); mx,my=np.gradient(wx)/dt,np.gradient(wy)/dt; to=np.arctan2(wy-y,wx-x); wrap=lambda v:(v+np.pi)%(2*np.pi)-np.pi
    return dict(set=s,case=k,ok=h["ok"],seen=(h.get("first_seen_s") or 0)+t0+off+15,t=t,d=np.hypot(wx-x,wy-y),h=np.median(g["z"][:50])-np.interp(t,tg,g["z"]),bear=np.degrees(wrap(to-ya)),turned=np.degrees(abs(wrap(np.arctan2(my,mx)-to-np.pi))),
        walk=np.hypot(mx,my),fwd=(np.interp(t,tg,g["vx"])*np.cos(ya)+np.interp(t,tg,g["vy"])*np.sin(ya)),state=np.array([r["state"] for r in R]),src=np.array([r["range_source"] for r in R]),rng=np.array([f(r["range_m"]) for r in R]),fol=np.array([f(r["follow_range_m"]) for r in R]),
        cmd=np.array([f(r["forward_cmd_m_s"]) for r in R]),along=np.array([f(r["target_along_m_s"]) for r in R]),boxh=np.array([f(r["box_h"]) for r in R]),alt=np.array([f(r["alt_seen_m"]) for r in R]),ident=np.array([f(r["identity_score"]) for r in R]))
if __name__=="__main__":
    J=[(s,k) for s in ("walk48","walk50","walk53","walk54") for k in json.load(open(f"{REPO}/tools/one_button/cases/{s}.json"))["cases"] if os.path.exists(F+s+"/"+k+"/flight.ulg")]
    for n in range(5):
        try:
            with ProcessPoolExecutor(8) as ex: X=[x for x in ex.map(one,J,chunksize=3,timeout=300) if x]; break
        except BrokenProcessPool: print("a helper crashed: again",flush=True)
    pickle.dump(X,open(os.path.expanduser("~/fast_sim/gz_truth2.pkl"),"wb")); print(len(X),"flights kept")
