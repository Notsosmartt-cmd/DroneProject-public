"""Did each motor really pull what it was ordered? The battery current learned from the flights of 14 December (four equal motors), then today's
run-ups, with each motor in turn taken as not pulling (wiki H17). python current.py ROOT"""
import glob,os,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pyulog import ULog
R=sys.argv[1] if len(sys.argv)>1 else "."; NM=["front right","rear left","front left","rear right"]
def ser(f,tau=.08):
    u=ULog(f,["actuator_motors","battery_status","vehicle_status","vehicle_attitude"]); g={d.name:d.data for d in u.data_list if d.multi_id==0}; t0=u.start_timestamp
    m=g["actuator_motors"]; tm=(m["timestamp"]-float(t0))/1e6; c=np.nan_to_num(np.array([m[f"control[{i}]"] for i in range(4)])); b=g["battery_status"]; tb=(b["timestamp"]-float(t0))/1e6
    s=tm[np.argmax(c.mean(0)>.03)]; t=np.arange(s-.3,tm[-1]-.1,.02); C=np.array([np.interp(t,tm,x) for x in c]); W=C.copy()
    for k in range(1,len(t)): W[:,k]=W[:,k-1]+(C[:,k]-W[:,k-1])*(.02/tau)                   # the motor's speed follows its order with a lag
    dW=np.gradient(W,.02,axis=1); a=g["vehicle_attitude"]; q=[a[f"q[{i}]"] for i in range(4)]; ro=np.degrees(np.arctan2(2*(q[0]*q[1]+q[2]*q[3]),1-2*(q[1]**2+q[2]**2)))
    k=(tb>s)&(tb<t[-1])&(b["current_a"]>.2); f3=np.array([np.interp(tb[k],t,x**3) for x in W]); f2=np.array([np.interp(tb[k],t,x**2) for x in W]); ac=np.array([np.interp(tb[k],t,np.clip(W[i]*dW[i],0,None)) for i in range(4)])
    return tb[k]-s,f2,f3,ac,b["current_a"][k],b["voltage_v"][k],np.interp(tb[k],(a["timestamp"]-float(t0))/1e6,ro),np.array([np.interp(tb[k],tm,x) for x in c])
if __name__=="__main__":
    good=[f for n in (23,24,26,27,28,29,30,31,32,34) for f in glob.glob(R+f"/data/flight-review-2026-12-14/**/log_{n}.ulg",recursive=True)]
    with ProcessPoolExecutor(6) as ex: Q=list(ex.map(ser,good))
    ok=[ (q[7].min(0)>.15)&(abs(q[6])<15) for q in Q]
    A=np.vstack([np.c_[q[1].sum(0),q[2].sum(0),q[3].sum(0),np.ones(len(q[0]))][k] for q,k in zip(Q,ok)]); Y=np.hstack([q[4][k] for q,k in zip(Q,ok)])
    from itertools import product
    w=np.linalg.lstsq(A,Y,rcond=None)[0]
    if (w[:3]<0).any():
        best=None
        for keep in product([0,1],repeat=3):
            if sum(keep)==0: continue
            j=[i for i in range(3) if keep[i]]+[3]; x=np.linalg.lstsq(A[:,j],Y,rcond=None)[0]
            if (x[:-1]>=0).all():
                e=np.std(Y-A[:,j]@x)
                if best is None or e<best[0]: best=(e,j,x)
        w=np.zeros(4); w[best[1]]=best[2]
    print("learned from",len(Y),"readings of 14 December: scatter %.1f A, mean %.1f A, weights"%(np.std(Y-A@w),Y.mean()),w.round(1))
    for n in("rotated","spin2"):
        t,f2,f3,ac,I,V,ro,c=ser(R+f"/sim/flights/real/field_2026-12-19_{n}/flight.ulg"); end=7.5 if n=="rotated" else 14.4
        P=lambda on:(f2*on[:,None]).sum(0)*w[0]+(f3*on[:,None]).sum(0)*w[1]+(ac*on[:,None]).sum(0)*w[2]+w[3]
        print(n)
        for a,b in((.5,1.0),(1.0,1.4),(1.4,1.8),(1.8,2.4),(2.4,4.0),(4.0,end)):
            k=(t>=a)&(t<b)
            if k.sum(): print("   %.1f-%.1f s orders %s lean %+.0f | measured %4.1f A | all pulling %4.1f"%(a,b,c[:,k].mean(1).round(2),ro[k].mean(),I[k].mean(),P(np.ones(4))[k].mean())+"".join(" | no %s %4.1f"%(NM[i],P(np.array([j!=i for j in range(4)],float))[k].mean()) for i in range(4)))
        k=(t>1.2)&(t<end); print("   typical miss over 1.2 s to the kill, A: all pulling %.1f"%np.sqrt(np.mean((P(np.ones(4))-I)[k]**2)),"".join("; no %s %.1f"%(NM[i],np.sqrt(np.mean((P(np.array([j!=i for j in range(4)],float))-I)[k]**2))) for i in range(4)))
