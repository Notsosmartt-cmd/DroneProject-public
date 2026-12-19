# One take-off, from the motors' start: attitude, what was asked, what the controller's memory (integral) did, orders to the motors.
import sys, numpy as np
from pyulog import ULog
f=sys.argv[1]; T1=float(sys.argv[2]) if len(sys.argv)>2 else 12; st=float(sys.argv[3]) if len(sys.argv)>3 else .25
u=ULog(f); g={}
for d in u.data_list: g.setdefault(d.name,d.data) if d.multi_id==0 else None
t0=u.start_timestamp; T=lambda d:(d["timestamp"].astype(float)-t0)/1e6
m=g["actuator_motors"]; tm=T(m); c=np.nan_to_num(np.array([m[f"control[{i}]"] for i in range(4)])); on=np.argmax(c.mean(0)>.03); z=tm[on]
a=g["vehicle_attitude"]; q=np.array([a[f"q[{i}]"] for i in range(4)]); ta=T(a)
R=np.degrees(np.arctan2(2*(q[0]*q[1]+q[2]*q[3]),1-2*(q[1]**2+q[2]**2))); P=np.degrees(np.arcsin(np.clip(2*(q[0]*q[2]-q[3]*q[1]),-1,1))); Y=np.degrees(np.unwrap(np.arctan2(2*(q[0]*q[3]+q[1]*q[2]),1-2*(q[2]**2+q[3]**2))))
w=g["vehicle_angular_velocity"]; tw=T(w); W=np.degrees(np.array([w[f"xyz[{i}]"] for i in range(3)])); s=g["vehicle_rates_setpoint"]; r=g.get("rate_ctrl_status"); p=g["vehicle_local_position"]; b=g["battery_status"]; th=g.get("vehicle_thrust_setpoint"); tq=g.get("vehicle_torque_setpoint")
I=lambda t,x,y:float(np.interp(t,x,y)); z0=I(z,T(p),p["z"]); y0=I(z,ta,Y)
for x in u.logged_messages: print("  %.2f %s"%((x.timestamp-t0)/1e6-z,x.message[:90]))
v=g["vehicle_status"]; l=None
for i in range(len(v["timestamp"])):
    k=(int(v["arming_state"][i]),int(v["nav_state"][i]))
    if k!=l: print("  %.2f arming,mode %s"%(T(v)[i]-z,k)); l=k
for n in("vehicle_land_detected","takeoff_status"):
    d=g.get(n)
    if d is not None:
        ks=[k for k in("ground_contact","maybe_landed","landed","takeoff_state") if k in d]; l=None
        for i in range(len(d["timestamp"])):
            k=tuple(int(d[x][i]) for x in ks)
            if k!=l: print("  %.2f %s"%(T(d)[i]-z,dict(zip(ks,k)))); l=k
print("t from motors' start | roll pitch yaw | rates | wanted rates | integral r p y | m1FR m2RL m3FL m4RR | climbed | V A")
for t in np.arange(-.5,T1,st):
    h=t+z
    if h>tm[-1]: break
    print("%5.2f | %5.1f %5.1f %6.1f | %5.0f %5.0f %5.0f | %5.0f %5.0f %5.0f | %s | %.2f %.2f %.2f %.2f | %.2f | %.1f %.1f"%(t,I(h,ta,R),I(h,ta,P),I(h,ta,Y)-y0,*[I(h,tw,W[i]) for i in range(3)],*[np.degrees(I(h,T(s),s[k])) for k in("roll","pitch","yaw")]," ".join("%+.2f"%I(h,T(r),r[k]) for k in("rollspeed_integ","pitchspeed_integ","yawspeed_integ")) if r is not None else "-",*[I(h,tm,c[i]) for i in range(4)],z0-I(h,T(p),p["z"]),I(h,T(b),b["voltage_v"]),I(h,T(b),b["current_a"])))
