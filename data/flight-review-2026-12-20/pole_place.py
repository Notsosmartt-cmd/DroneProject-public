# The feeder pole's place, from its column and the width of its tube in the pictures (by eye from pole.py's sheet) and the drone's path by the Pixhawk (clock.py's clock).
# Fitted in pixels: the pole's place, the tube's width, the picture's age and the camera's turn. Local metres.
import numpy as np
D="G:/DroneProject/sim/flights/real/field_2026-12-20_pole/"; p=np.load(D+"path.npz"); Y=np.unwrap(p["yaw"]); I=lambda t,k:np.interp(t,p["t"],Y if k=="yaw" else p[k]); F=979.8
t=np.array([120.30,120.80,121.07,121.27,121.47,121.67,121.90,122.13,122.37]); c=np.array([912,835,700,623,566,495,447,340,194.]); w=np.array([45,50,57,np.nan,66,np.nan,89,125,209])
def view(q,lag,turn,T): y=I(T-lag,"yaw"); n=q[0]-I(T-lag,"n")-.08*np.cos(y); e=q[1]-I(T-lag,"e")-.08*np.sin(y); a=y+np.radians(turn); x=n*np.cos(a)+e*np.sin(a); return x,-n*np.sin(a)+e*np.cos(a)
def cost(v,c,w,k):
    x,s=view(v[:2],v[3],v[4],t); x=np.maximum(x,.05); r=np.r_[(480+F*s/x-c)[k]/12,((F*v[2]/x-w)/(5+.08*w))[k],(v[2]-.15)/.04,(v[3]-.05)/.06,(v[4]-0)/6]; return np.nansum(np.minimum(r**2,25))
def fit(c,w,k,rng,starts=40):
    b=(9e9,None)
    for _ in range(starts):
        y=I(122.,"yaw"); r=rng.uniform(.6,2.5); a=y+np.radians(rng.uniform(-25,10)); v=np.array([I(122.,"n")+r*np.cos(a),I(122.,"e")+r*np.sin(a),.15,.05,0.]); s=np.array([.3,.3,.03,.04,3]); f=cost(v,c,w,k)
        for i in range(900):
            u=v+s*rng.normal(size=5)*(.995**i+.02); g=cost(u,c,w,k)
            if g<f: v,f=u,g
        if f<b[0]: b=(f,v)
    return b
rng=np.random.default_rng(3); al=np.arange(9); f,v=fit(c,w,al,rng,60); x,s=view(v[:2],v[3],v[4],t)
print("fit: misfit %.1f over 15 readings; tube %.2f m wide, picture %.2f s old, camera turned %+.0f deg"%(f,*v[2:])); print("  columns off by",np.round(480+F*s/x-c).astype(int),"widths",np.round(F*v[2]/x).astype(int),"read",w)
g=np.arange(120,127,.02); near=[]
for _ in range(40):
    k=np.sort(rng.choice(9,8,False)); z=fit(c+rng.normal(0,8,9),w*(1+rng.normal(0,.08,9)),k,rng,6)[1]; m=np.hypot(I(g,"n")-z[0],I(g,"e")-z[1]); near.append((m.min(),g[m.argmin()]))
near=np.array(near); print("nearest the drone's middle came to the pole, seen from above: %.2f m (80%% of tries %.2f to %.2f), at %.1f s"%(np.median(near[:,0]),*np.percentile(near[:,0],[10,90]),np.median(near[:,1])))
for q in np.arange(121,124.3,.25): dn,de=v[0]-I(q,"n"),v[1]-I(q,"e"); h=np.hypot(dn,de); print("  %.2f s: %.2f m from the pole, speed %.1f m/s, towards it %.1f, climbing %.1f, %.1f m above the follow's height"%(q,h,np.hypot(I(q,"vn"),I(q,"ve")),(dn*I(q,"vn")+de*I(q,"ve"))/h,-I(q,"vz"),I(121.5,"z")-I(q,"z")))
q=122.1; V=np.array([I(q,"vn"),I(q,"ve")]); W=v[:2]-np.array([I(q,"n"),I(q,"e")]); s=W@V/(V@V); print("straight on at 122.1 s's speed: past the pole at %.2f m after %.1f s"%(np.linalg.norm(W-s*V),s))
