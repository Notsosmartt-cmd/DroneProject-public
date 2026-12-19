"""The drone stands on its narrow body. Today's real orders, each motor with its share of lift, tipping about the body's edge: which weak motor gives the
lean that was logged? Same freedom for every guess: half width of the stance, height of the middle of mass, strength of all motors (wiki H17).
python tip.py ROOT"""
import os,sys,itertools,numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from compare import ld
R=sys.argv[1] if len(sys.argv)>1 else "."; G=9.81; M=.73; D=.0884; IX=.0035; DT=.002      # mass and arm of the fitted model; turning inertia an estimate
NM=["FR","RL","FL","RR"]; SIDE=np.array([1,-1,-1,1.])                                       # right +, left -
GUESS={"all four lift":[1,1,1,1]}
for i,n in enumerate(NM):
    for s in(0.,.2,.5,-.4): v=[1]*4; v[i]=s; GUESS[f"{n} gives {s:+.0%}"]=v
GUESS["left pair gives nothing"]=[1,0,0,1]; GUESS["FL and RR changed over"]="swap"
def lean(C,t,g,b,h,k):
    if g=="swap": C=C[[0,1,3,2]]; g=[1,1,1,1]
    T=k*M*G/(4*.57**2)*np.array(g)[:,None]*C**2; th=0.;w=0.;out=np.empty(len(t)); hit=np.radians(24.)     # beyond this the left or right propellers are on the ground
    for j in range(len(t)):
        if th==0:
            # on both edges: it starts to tip when the push about one edge beats the weight
            ml=(T[:,j]*(SIDE*D+b)).sum()-M*G*b; mr=-(T[:,j]*(SIDE*D-b)).sum()-M*G*b
            if ml>0: w-=ml/(IX+M*(b*b+h*h))*DT; th+=w*DT
            elif mr>0: w+=mr/(IX+M*(b*b+h*h))*DT; th+=w*DT
            else: w=0.
        else:
            e=-np.sign(th); a=abs(th); mom=(T[:,j]*(SIDE*D*e+b)).sum()-M*G*(b*np.cos(a)-h*np.sin(a)); w+=(-e*mom/(IX+M*(b*b+h*h))-1.5*w)*DT; n=th+w*DT
            if n*th<=0: n=0.;w=0.
            if abs(n)>hit: n=np.sign(n)*hit; w=0.
            th=n
        out[j]=np.degrees(th)
    return out
def one(a):
    n,g=a; E=[]
    for f,end in(("rotated",3.4),("spin2",5.4)):
        _,tm,c,ta,Ro,P,Y,tw,W,tp,z=ld(f"{R}/sim/flights/real/field_2026-12-19_{f}/flight.ulg"); s=tm[np.argmax(c.mean(0)>.03)]; t=np.arange(0,end,DT); C=np.array([np.interp(s+t-.06,tm,x) for x in c]); E.append((C,t,np.interp(s+t,ta,Ro)-np.interp(s,ta,Ro)))
    best=None
    for b,h,k in itertools.product((.015,.019,.025,.035,.06,.09),(.02,.035,.05),(.8,1.,1.2)):
        e=[float(np.sqrt(np.mean((lean(C,t,g,b,h,k)-r)**2))) for C,t,r in E]
        if best is None or np.mean(e)<np.mean(best[0]): best=(e,b,h,k,[float(lean(C,t,g,b,h,k)[int(x/DT)]) for (C,t,r),x in zip(E,(2.,2.5))])
    return n,best
if __name__=="__main__":
    with ProcessPoolExecutor(10) as ex: Q=sorted(ex.map(one,GUESS.items()),key=lambda q:np.mean(q[1][0]))
    print("logged lean: -10 at 2.0 s (16:21), -21 at 2.5 s (16:52). Miss in degrees over the run-up, best stance for each guess")
    for n,(e,b,h,k,l) in Q: print("%-26s miss %4.1f and %4.1f | half width %.1f cm, mass %.1f cm up, strength %.1f | gives %+.0f and %+.0f"%(n,*e,100*b,100*h,k,*l))
