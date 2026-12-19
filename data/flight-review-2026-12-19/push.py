"""Which way does the drone push when one motor's order rises? Turning acceleration against the squared orders 40 to 90 ms earlier, slow parts removed.
First on simulated flights whose wiring is known, then on the real ones (wiki H17)."""
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from compare import ld
R=sys.argv[1]; S=R+"/sim/flights/takeoff/corners1/"; F=R+"/sim/flights/real/"
def est(fs,a,b):
    X=[];Y=[]
    for f in fs:
        g,tm,c,ta,Ro,P,Yw,tw,W,tp,z=ld(f); s=tm[np.argmax(c.mean(0)>.03)]; t=np.arange(s+a,min(s+b,tm[-1],tw[-1])-.2,.05)
        w=np.array([np.interp(t,tw,W[i]) for i in range(2)]); D=np.gradient(w,.05,axis=1); C=np.array([np.interp(t-.065,tm,x)**2 for x in c]); h=lambda v:v-np.array([np.convolve(q,np.ones(13)/13,"same") for q in v])
        k=slice(8,-8); X.append(np.vstack([h(C),h(w)])[:,k]); Y.append(h(D)[:,k])
    X=np.hstack(X).T; Y=np.hstack(Y).T; rng=np.random.default_rng(0); B=[]
    n=len(X); L=20
    for _ in range(300):
        i=np.concatenate([np.arange(j,j+L) for j in rng.integers(0,n-L,n//L)]); B.append(np.linalg.lstsq(X[i],Y[i],rcond=None)[0][:4])
    B=np.array(B); return B.mean(0),B.std(0),n
print("push to roll right / nose up for each order (front right, rear left, front left, rear right); as wired it should be  - + + -  /  + - + -")
for nm,fs,a,b in (("simulated, as set",[S+"as_set_1/flight.ulg",S+"as_set_2/flight.ulg"],1.6,14),("simulated, FL-RR changed over",[S+"swap_fl_rr/flight.ulg"],1.2,8),("real, today, both",[F+"field_2026-12-19_rotated/flight.ulg",F+"field_2026-12-19_spin2/flight.ulg"],1.2,14.3)):
    m,s,n=est(fs,a,b if "real" not in nm else 7.4); print("%-30s n %d | roll "%(nm,n)+"  ".join("%+.0f±%.0f"%(x,y) for x,y in zip(m[:,0],s[:,0]))+" | nose "+"  ".join("%+.0f±%.0f"%(x,y) for x,y in zip(m[:,1],s[:,1])))
