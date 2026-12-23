"""Where the wearer is after a loss: the guess of walk_on.hpp made again from Gazebo flights (finding 271). Needs gz_truth.pkl, the true places beside the logs."""
import csv,glob,os,pickle,numpy as np
from concurrent.futures import ProcessPoolExecutor
from concurrent.futures.process import BrokenProcessPool
F=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))+"/sim/flights/takeoff/"; f=lambda x: float(x) if x not in ("",None) else np.nan; wrap=lambda v:(v+180)%360-180
WAYS=[(w,v) for w in (0.3,0.4,0.5,0.7,1.0,1.5) for v in ("fit",)]+[(0.5,"same speed"),(0.4,"same speed"),(0.0,"stands")]
def one(x):
    d=F+x["set"]+"/"+x["case"]; run=[q for q in glob.glob(d+"/run_*.csv") if "_vision" not in q and "_gf" not in q][0]; R=[r for r in csv.DictReader(open(run)) if r["state"] in("tracking","lost","holding")]
    c=lambda k: np.array([f(r[k]) for r in R]); ts,cap,cx,fr,n,e,yaw,rg=map(c,("t_s","capture_s","box_cx","frame_id","north_m","east_m","yaw_deg","range_m")); st=x["state"]; t=x["t"]; yu=np.degrees(np.unwrap(np.radians(np.nan_to_num(yaw)))); out=[]
    new=np.flatnonzero((np.diff(np.r_[-1,np.nan_to_num(fr,nan=-1)])!=0)&np.isfinite(cx)&np.isfinite(rg)&(rg>0)); tc=cap[new]-.1; pn,pe,py=np.interp(tc,ts,n),np.interp(tc,ts,e),np.interp(tc,ts,yu); a=np.radians(py)+np.arctan((cx[new]-480)/979.8); N,E=pn+(rg[new]+.08)*np.cos(a),pe+(rg[new]+.08)*np.sin(a)
    lost=(st!="tracking")&(t>x["seen"]); ed=np.flatnonzero(np.diff(np.r_[0,lost.astype(int),0]))
    for i,j in zip(ed[::2],ed[1::2]):
        L=t[min(j,len(t)-1)]-t[i]
        if L<2.5: continue
        k=np.flatnonzero(new<i)[-60:]
        if len(k)<8: continue
        T0=tc[k[-1]]
        for (w,how) in WAYS:
            q=k[T0-tc[k]<=max(w,1e-9)]; vn=ve=0.
            if w>0 and len(q)>=4:
                vn,ve=np.polyfit(tc[q]-T0,N[q],1)[0],np.polyfit(tc[q]-T0,E[q],1)[0]; v=np.hypot(vn,ve)
                if how=="same speed":
                    qq=k[(T0-tc[k]<=4)]; far=np.hypot(N[qq[-1]]-N[qq[0]],E[qq[-1]]-E[qq[0]]); sp=np.median(np.hypot(np.diff(N[qq[::7]]),np.diff(E[qq[::7]]))/np.maximum(.1,np.diff(tc[qq[::7]]))) if len(qq)>14 else v; vn,ve=(vn/v*sp,ve/v*sp) if v>.3 else (0,0); v=np.hypot(vn,ve)
                s=0 if v<.3 else 2/v if v>2 else 1; vn*=s; ve*=s
            p0=np.median(N[k[-3:]]),np.median(E[k[-3:]])
            for dt in (1.,2.,3.,4.):
                m=i+int(dt/.05)
                if m>=j or m>=len(t): break
                g=ts[m]-T0; gb=wrap(np.degrees(np.arctan2(p0[1]+ve*g-e[m],p0[0]+vn*g-n[m]))-yaw[m]); tb=x["bear"][m]; out.append((w,how,dt,abs(wrap(gb-tb)),np.sign(gb)==np.sign(tb) if abs(tb)>26 else np.nan,abs(wrap(gb-tb))<26))
    return out
if __name__=="__main__":
    X=pickle.load(open(os.path.expanduser("~/fast_sim/gz_truth.pkl"),"rb"))+[x for x in pickle.load(open(os.path.expanduser("~/fast_sim/gz_truth2.pkl"),"rb")) if x["set"] in("walk53","walk54")]
    for z in range(4):
        try:
            with ProcessPoolExecutor(8) as ex: O=[o for l in ex.map(one,X,chunksize=4,timeout=200) for o in l]; break
        except BrokenProcessPool: print("a helper crashed: again")
    print(len(X),"flights; losses over 2.5 s:",sum(1 for o in O if o[:3]==(1.0,"fit",1.)))
    print("their walk from the last   | error of the guess, middle, after 1, 2, 3, 4 s | within 26 deg (in the picture if faced) | the shorter way, when out of the picture")
    for w,how in WAYS:
        r=[[o for o in O if o[0]==w and o[1]==how and o[2]==dt] for dt in (1.,2.,3.,4.)]
        print(f"  {w:.1f} s, {how:11s} |","  ".join(f"{np.median([o[3] for o in q]):4.0f}" for q in r),"deg |","  ".join(f"{np.mean([o[5] for o in q]):4.0%}" for q in r),"|","  ".join(f"{np.nanmean([o[4] for o in q]):4.0%}" for q in r),"| n",[len(q) for q in r])
