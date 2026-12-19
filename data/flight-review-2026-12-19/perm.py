# Which motor really got which order? Every mapping of the four orders (and one dead motor) against what the drone did on the ground in both run-ups.
import itertools,numpy as np
from compare import ld
NM=["FR","RL","FL","RR"]; SR=np.array([-1,1,1,-1]); SP=np.array([1,-1,1,-1]); SY=np.array([1,1,-1,-1])   # push to roll right, nose up, turn right, by place
D=[]
for n in("rotated","spin2"):
    g,tm,c,ta,R,P,Y,tw,W,tp,z=ld(f"G:/DroneProject/sim/flights/real/field_2026-12-19_{n}/flight.ulg"); s=tm[np.argmax(c.mean(0)>.03)]
    end=7.0 if n=="rotated" else 14.4
    for t in np.arange(1.2,end,.15):
        C=np.array([np.interp(np.linspace(s+t-.25,s+t-.05,5),tm,x).mean() for x in c])**2; k=(tw>s+t-.1)&(tw<s+t+.15)
        D.append((n,t,C,np.interp(s+t,ta,R),np.interp(s+t,ta,P),np.polyfit(tw[k],W[2][k],1)[0] if k.sum()>3 else 0,W[2][k].mean()))
C=np.array([d[2] for d in D]); roll=np.array([d[3] for d in D]); yr=np.array([d[6] for d in D]); ya=np.array([d[5] for d in D]); pit=np.array([d[4] for d in D])
lean=roll<-5; spin=yr<-.5
rows=[]
for p in itertools.permutations(range(4)):
    G=C[:,p]                                  # place i receives order p[i]
    for dead in(None,0,1,2,3):
        H=G.copy(); 
        if dead is not None: H[:,dead]=0
        r,q,y=H@SR,H@SP,H@SY
        early=np.array([1.2<=d[1]<1.7 for d in D])
        rows.append(((r[lean]<0).mean(),(y[spin]<0).mean(),-np.corrcoef(r,-roll)[0,1],q[early].mean(),r[early].mean(),p,dead))
score=lambda x:x[0]+x[1]
rows.sort(key=score,reverse=True); print("leaning left in",lean.sum(),"and turning left in",spin.sum(),"of",len(D),"moments")
for x in rows[:9]+[r for r in rows if r[5]==(0,1,2,3)]:
    print("lean explained %3.0f%%, turn explained %3.0f%%, early nose-up push %+.2f, early roll push %+.2f |"%(100*x[0],100*x[1],x[3],x[4]),", ".join(f"{NM[i]} gets {NM[x[5][i]]}" for i in range(4) if x[5][i]!=i) or "wired as set","| dead:",NM[x[6]] if x[6] is not None else "none")
