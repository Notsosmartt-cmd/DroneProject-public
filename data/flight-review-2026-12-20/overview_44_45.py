# First look at the two flights with the 4 m follow (PX4 logs 44, 45): modes, arming, failsafes, companion link, setpoint gaps, height, battery.
import sys, numpy as np
from pyulog import ULog
NAV={0:"Manual",1:"Altctl",2:"Posctl",3:"Mission",4:"Loiter(Hold)",5:"RTL",10:"Acro",12:"Descend",13:"Termination",14:"Offboard",15:"Stab",17:"Takeoff",18:"Land",19:"Follow",20:"PrecLand",22:"VTOL takeoff"}
D="G:/DroneProject/sim/flights/real/field_2026-12-21_far/"
for n in (44,45):
    u=ULog(D+"log_%d.ulg"%n); d={(x.name,x.multi_id):x.data for x in u.data_list}; s0=u.start_timestamp; T=lambda k,i=0:(d[(k,i)]["timestamp"].astype(float)-s0)/1e6
    print("\n===== log",n,"length %.0f s"%((u.last_timestamp-s0)/1e6))
    vs=d[("vehicle_status",0)]; t=T("vehicle_status"); prev=None
    for i in range(len(t)):
        k=(int(vs["arming_state"][i]),int(vs["nav_state"][i]),int(vs["failsafe"][i]))
        if k!=prev: print("  %6.1f s  armed=%s  mode=%-12s failsafe=%d"%(t[i],k[0]==2,NAV.get(k[1],k[1]),k[2])); prev=k
    for m in u.logged_messages:
        txt=m.message
        if any(w in txt.lower() for w in ("fail","offboard","lost","regain","land","arm","takeoff","battery","warn","critical","link","rc ","emergency","geofence","mode")): print("  msg %6.1f s  %s"%((m.timestamp-s0)/1e6,txt[:110]))
    if ("offboard_control_mode",0) in d:
        to=T("offboard_control_mode"); g=np.diff(to); big=np.flatnonzero(g>0.5)
        print("  offboard setpoints from %.1f to %.1f s, %d gaps over 0.5 s:"%(to[0],to[-1],len(big)),[("%.1f"%to[i],"%.1f s"%g[i]) for i in big][:12])
    for k in [x for x in d if x[0]=="telemetry_status"]:
        ts=T(*k); hb=d[k]
        cols=[c for c in hb.keys() if c.startswith("heartbeat_type_onboard_controller") or c=="heartbeat_component_onboard_controller"]
        if cols: 
            v=hb[cols[0]]; ch=np.flatnonzero(np.diff(v.astype(int))!=0)+1
            print("  telemetry %s: onboard-computer heartbeat %s at start, changes:"%(k[1],bool(v[0])),[("%.1f"%ts[i],int(v[i])) for i in ch][:12])
    lp=d[("vehicle_local_position",0)]; tl=T("vehicle_local_position"); arm=vs["arming_state"]==2
    if arm.any():
        a0,a1=max(0,t[np.argmax(arm)]),t[len(arm)-1-np.argmax(arm[::-1])]; f=(tl>a0)&(tl<a1)
        print("  armed %.1f..%.1f; height over start: most %.2f m; ground speed most %.2f m/s"%(a0,a1,-(lp["z"][f]-lp["z"][f][0]).min(),np.hypot(lp["vx"],lp["vy"])[f].max()))
    b=d[("battery_status",0)]; tb=T("battery_status"); print("  battery %.2f -> %.2f V, least %.2f V, used %.0f mAh, warning max %d"%(b["voltage_v"][0],b["voltage_v"][-1],b["voltage_v"][b["voltage_v"]>5].min(),np.nanmax(b["discharged_mah"]),b["warning"].max()))
