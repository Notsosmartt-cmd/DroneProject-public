# For each flight: the run-up from the motors' start to the lift or the first lean; then, in the air, what each motor does to the drone.
import glob,re,sys,numpy as np
from concurrent.futures import ProcessPoolExecutor
from pyulog import ULog
N=["vehicle_attitude","vehicle_angular_velocity","actuator_motors","vehicle_local_position","battery_status","vehicle_status","vehicle_attitude_setpoint"]
def ld(f):
    u=ULog(f,N); g={}
    for d in u.data_list:
        if d.multi_id==0: g[d.name]=d.data
    t0=u.start_timestamp; T=lambda n:(g[n]["timestamp"].astype(float)-t0)/1e6
    m=g["actuator_motors"]; tm=T("actuator_motors"); c=np.nan_to_num(np.array([m[f"control[{i}]"] for i in range(4)]))
    a=g["vehicle_attitude"]; q=np.array([a[f"q[{i}]"] for i in range(4)]); ta=T("vehicle_attitude")
    R=np.degrees(np.arctan2(2*(q[0]*q[1]+q[2]*q[3]),1-2*(q[1]**2+q[2]**2))); P=np.degrees(np.arcsin(np.clip(2*(q[0]*q[2]-q[3]*q[1]),-1,1))); Y=np.degrees(np.unwrap(np.arctan2(2*(q[0]*q[3]+q[1]*q[2]),1-2*(q[2]**2+q[3]**2))))
    w=g["vehicle_angular_velocity"]; W=np.array([w[f"xyz[{i}]"] for i in range(3)]); p=g["vehicle_local_position"]
    return g,tm,c,ta,R,P,Y,T("vehicle_angular_velocity"),W,T("vehicle_local_position"),p["z"]
def one(f):
    try: g,tm,c,ta,R,P,Y,tw,W,tp,z=ld(f)
    except Exception as e: return f,None,str(e)
    if c.mean(0).max()<.2: return f,None,"no run-up"
    s=tm[np.argmax(c.mean(0)>.03)]; I=np.interp; r0,p0,y0=I(s,ta,R),I(s,ta,P),I(s,ta,Y); rows=[]
    k=(ta>s)&(ta<s+12); lean=ta[k][np.argmax(np.hypot(R[k]-r0,P[k]-p0)>4)]-s
    for t in (lean-.3,lean,lean+.3): rows.append("%.1fs [%s] roll %+.0f pitch %+.0f yaw %+.0f"%(t," ".join("%.2f"%I(s+t,tm,c[i]) for i in range(4)),I(s+t,ta,R)-r0,I(s+t,ta,P)-p0,I(s+t,ta,Y)-y0))
    return f,(p0,r0,rows),None
def air(f):
    # airborne: turning acceleration against the squared orders, delayed 60 ms
    g,tm,c,ta,R,P,Y,tw,W,tp,z=ld(f); h=-(np.interp(tw,tp,z)); s=tm[np.argmax(c.mean(0)>.03)]; h-=np.interp(s,tw,h); C=np.array([np.interp(tw-.06,tm,c[i]) for i in range(4)])
    k=(h>.35)&(C.mean(0)>.4)&(np.abs(np.interp(tw,ta,R))<25); D=np.array([np.gradient(np.convolve(W[i],np.ones(5)/5,"same"),tw) for i in range(3)])
    return C[:,k]**2,D[:,k],(np.interp(tw,ta,Y)[k].min() if k.any() else 0,np.interp(tw,ta,Y)[k].max() if k.any() else 0)
if __name__=="__main__":
    G=lambda n:[x for x in glob.glob(f"G:/DroneProject/data/**/log_{n}*.ulg",recursive=True) if re.search(rf"log_{n}[_.]",x) and "gazebo" not in x and "12-7" not in x]
    old=[f for n in range(7,35) for f in G(n)[:1]]; new=["G:/DroneProject/sim/flights/real/field_2026-12-19_rotated/flight.ulg","G:/DroneProject/sim/flights/real/field_2026-12-19_spin2/flight.ulg"]
    with ProcessPoolExecutor(8) as ex:
        print("first lean of 4 degrees after the motors' start; orders front right, rear left, front left, rear right")
        for f,r,e in ex.map(one,old+new):
            n=re.search(r"log_\d+|rotated|spin2",f)[0]; print(n,e if r is None else "stands at pitch %.0f | "%r[0]+" | ".join(r[2]))
        Q=list(ex.map(air,[f for n in(23,24,26,27,28,29,30,32,34) for f in G(n)[:1]]))
    X=np.hstack([q[0] for q in Q]); D=np.hstack([q[1] for q in Q]); print("in the air, earlier flights:",X.shape[1],"samples; effect of each motor (FR RL FL RR) on")
    for i,nm in enumerate(("roll right","pitch up","yaw right")): print("  ",nm,np.linalg.lstsq(np.c_[X.T,np.ones(X.shape[1])],D[i],rcond=None)[0][:4].round(1))
    print("heading range in the air, deg:",[(round(float(q[2][1]-q[2][0]))) for q in Q])
