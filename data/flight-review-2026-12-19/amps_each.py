"""How many amps does each motor draw at full order? Battery current against the four orders, where a flight moved them about enough to tell them
apart (wiki H17, H18). Never below zero; scatter by leaving out blocks of 2 s. python amps_each.py ROOT"""
import glob,os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from current import ser,NM
from itertools import combinations
R=sys.argv[1]
def nn(A,y):
    best=None; n=A.shape[1]
    for r in range(n):
        for z in combinations(range(n-1),r):
            j=[i for i in range(n) if i not in z]; x=np.linalg.lstsq(A[:,j],y,rcond=None)[0]
            if (x[:-1]>=-1e-9).all():
                e=((A[:,j]@x-y)**2).sum()
                if best is None or e<best[0]: w=np.zeros(n); w[j]=x; best=(e,w)
    return best[1]
F={"December 14, flight 34":glob.glob(R+"/data/flight-review-2026-12-14/**/log_34.ulg",recursive=True)[0],"today 16:52, rear left loose":R+"/sim/flights/real/field_2026-12-19_spin2/flight.ulg","today 17:42, rear left tightened":R+"/sim/flights/real/field_2026-12-19_nolift/flight.ulg"}
END={"December 14, flight 34":30.5,"today 16:52, rear left loose":14.3,"today 17:42, rear left tightened":36.0}
for n,f in F.items():
    res=None
    for tau in(.03,.06,.1,.15,.22):
        t,f2,f3,ac,I,V,ro,c=ser(f,tau); k=(t>1.0)&(t<END[n]); A=np.c_[f3[:,k].T,np.ones(k.sum())]; w=nn(A,I[k]); e=np.std(I[k]-A@w)
        if res is None or e<res[0]: res=(e,tau,A,I[k],t[k],w)
    e,tau,A,y,t,w=res; J=[nn(A[(t<a)|(t>=a+2)],y[(t<a)|(t>=a+2)]) for a in np.arange(1,t[-1],2)]; J=np.array(J)
    print("%-34s readings %d, miss %.1f A | amps at full order: "%(n,len(y),e)+", ".join("%s %.0f (%.0f to %.0f)"%(NM[i],w[i],J[:,i].min(),J[:,i].max()) for i in range(4))+" | rest %.1f"%w[4])
