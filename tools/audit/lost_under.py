"""Where the wearer is while the drone has lost them, in the Gazebo walks of gazebo_truth.py (finding 271)."""
import pickle,os,numpy as np
P=lambda n: pickle.load(open(os.path.expanduser("~/fast_sim/"+n),"rb"))
S=[x for x in P("gz_truth2.pkl") if x["set"] in("walk48","walk53")]; T=sum((x["t"]>x["seen"]).sum() for x in S)*.05/60; rows=[]; tot=dict.fromkeys(("in the picture","below it, faced","beside it, over 2.5 m","beside it, nearer"),0.)
for x in S:
    n=(x["state"]!="tracking")&(x["t"]>x["seen"]); e=np.flatnonzero(np.diff(np.r_[0,n.astype(int),0])); t=x["t"]; down=np.degrees(np.arctan2(x["h"]-1.45,np.maximum(.05,x["d"]))); side=abs(x["bear"])>=26; low=down>=44.7
    for i,j in zip(e[::2],e[1::2]):
        L=t[min(j,len(t)-1)]-t[i]
        if L<3: continue
        w=slice(i,j); q=dict(zip(tot,((~side&~low)[w].sum()*.05,(~side&low)[w].sum()*.05,(side&(x["d"]>=2.5))[w].sum()*.05,(side&(x["d"]<2.5))[w].sum()*.05)))
        for k in q: tot[k]+=q[k]
        m=x["d"][w].min(); rows.append((L,m,x["d"][i],x["turned"][max(0,i-10)],x["h"][w].max()))
A=np.array(rows); print(f"released settings, {len(S)} flights, {T:.0f} min: {len(A)} losses over 3 s; nearest during them {np.percentile(A[:,1],(25,50,75)).round(1)} m; they passed within 1 m in {np.mean(A[:,1]<1):.0%}; highest the drone went {np.percentile(A[:,4],(25,50,75)).round(1)} m")
s=sum(tot.values()); print("where the wearer was meanwhile:",{k:f"{v/s:.0%}" for k,v in tot.items()})
for lo,hi in ((0,1),(1,2),(2,9)): m=(A[:,1]>=lo)&(A[:,1]<hi); print(f"   nearest {lo} to {hi} m: {m.sum()} losses, lasting {np.median(A[m][:,0]) if m.any() else 0:.1f} s")
