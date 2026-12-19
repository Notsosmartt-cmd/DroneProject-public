"""Which stick ended the automatic take-off, and how fast did it move? PX4's own rule (ManualControl.cpp, MovingDiff.hpp, v1.18.0) on the logged
sticks, and how steady the hover was (wiki H15, H12). python sticks.py LOG ..."""
import sys,numpy as np
from pyulog import ULog
for f in sys.argv[1:]:
    u=ULog(f,["manual_control_setpoint","vehicle_status","vehicle_local_position","vehicle_attitude","input_rc","manual_control_switches"]); d={x.name:x.data for x in u.data_list if x.multi_id==0}; st=float(u.start_timestamp); m=d["manual_control_setpoint"]; t=(m["timestamp"]-st)/1e6
    print(f.replace("\\","/").split("/")[-1],"| stick samples a second %.0f"%(1/np.median(np.diff(t)))); ev=[(e.timestamp-st)/1e6 for e in u.logged_messages if "took over" in e.message]
    rc=d["input_rc"]; tr=(rc["timestamp"]-st)/1e6
    for nm in("throttle","yaw","roll","pitch"):
        v=m[nm]; fl=0.; pk=(0,0); sg=0; n=0
        for i in range(1,len(t)):
            dt=t[i]-t[i-1]; r=(v[i]-v[i-1])/max(dt,1e-3); fl+=dt/(dt+.05)*(r-fl); s=np.sign(r); n=(n+1 if s==sg else 1) if s else n; sg=s or sg
            if abs(fl)>abs(pk[0]): pk=(fl,t[i])
        print("   %-8s from %+.2f, range %+.2f to %+.2f, fastest %.1f a second at %.2f s"%(nm,v[0],v.min(),v.max(),abs(pk[0]),pk[1]))
    for e in ev:
        print("   taken over at %.2f s; around it, throttle / yaw / roll / pitch (raw channels 3 4 1 2):"%e)
        for x in np.arange(max(t[0],e-.5),e+.6,.1): print("      %.2f  %s"%(x," ".join("%+.2f"%np.interp(x,t,m[k]) for k in("throttle","yaw","roll","pitch"))," ") if 0 else "      %.2f s  %s   raw %s"%(x," ".join("%+.2f"%np.interp(x,t,m[k]) for k in("throttle","yaw","roll","pitch"))," ".join("%.0f"%np.interp(x,tr,rc["values[%d]"%c]) for c in(2,3,0,1))))
    p=d["vehicle_local_position"]; tp=(p["timestamp"]-st)/1e6; v=d["vehicle_status"]; tv=(v["timestamp"]-st)/1e6; ld=tv[v["nav_state"]==18]
    if len(ld):
        k=(tp>ld[0]-30)&(tp<ld[0]); x,y,z=p["x"][k],p["y"][k],-p["z"][k]; r=np.hypot(x-x.mean(),y-y.mean()); a=d["vehicle_attitude"]; ta=(a["timestamp"]-st)/1e6; q=[a["q[%d]"%i] for i in range(4)]; ti=np.degrees(np.arccos(np.clip(1-2*(q[1]**2+q[2]**2),-1,1))); ka=(ta>ld[0]-30)&(ta<ld[0])
        print("   last 30 s of the hover: from its middle %.2f m typical, %.2f m most; height spread %.2f m (Pixhawk's own); lean %.1f deg typical, %.1f most"%(np.sqrt((r**2).mean()),r.max(),z.max()-z.min(),np.median(ti[ka]),ti[ka].max())); j=(tp>ld[0]); g=np.argmax(tp>ld[0]+5.7); print("   landing: moved %.2f m sideways from the order to land to the touch"%np.hypot(p["x"][g]-np.interp(ld[0],tp,p["x"]),p["y"][g]-np.interp(ld[0],tp,p["y"])))
