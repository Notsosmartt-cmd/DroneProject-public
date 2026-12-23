# Flight 40, 2026-12-20: modes, arming, switches, ground contact, battery, GPS, motors. Local metres only.
import numpy as np, sys
from pyulog import ULog
u=ULog("G:/DroneProject/sim/flights/real/field_2026-12-20_follow/log_40.ulg"); d={}
for x in u.data_list: d.setdefault((x.name,x.multi_id),x.data)
st=float(u.start_timestamp); T=lambda n,i=0:(d[(n,i)]["timestamp"]-st)/1e6; I=np.interp
print("log lasts %.0f s"%((u.last_timestamp-st)/1e6))
for m in u.logged_messages: print("  msg %.1f %s"%((m.timestamp-st)/1e6,m.message[:150]))
NAV={0:"Manual",1:"Altitude",2:"Position",3:"Mission",4:"Hold",5:"Return",14:"FOLLOW(Offboard)",15:"Stabilized",17:"Takeoff",18:"Land"}
def ch(n,k,f=lambda v:v,i=0):
    v=d[(n,i)][k]; t=T(n,i); j=np.r_[0,np.flatnonzero(np.diff(v.astype(float))!=0)+1]; return [(round(float(t[a]),2),f(v[a])) for a in j]
print("armed(2=yes):",ch("vehicle_status","arming_state",int)); print("arm reason:",ch("vehicle_status","latest_arming_reason",int)," disarm reason:",ch("vehicle_status","latest_disarming_reason",int))
print("mode:",ch("vehicle_status","nav_state",lambda v:NAV.get(int(v),int(v)))); print("failsafe:",ch("vehicle_status","failsafe",int))
print("landed:",ch("vehicle_land_detected","landed",int))
for k in("arm_switch","offboard_switch","kill_switch","return_switch","mode_slot"):
    if k in d[("manual_control_switches",0)]: print(k,ch("manual_control_switches",k,int))
ic=d[("input_rc",0)]; t=T("input_rc")
for c in range(12):
    v=ic.get("values[%d]"%c)
    if v is None: continue
    q=np.round(v/100.); j=np.r_[0,np.flatnonzero(np.diff(q)!=0)+1]
    if c>=4 and len(j)<60: print("channel",c+1,[(round(float(t[a]),1),int(v[a])) for a in j])
if ("vehicle_command",0) in d:
    vc=d[("vehicle_command",0)]; tc=T("vehicle_command"); print("commands:",[(round(float(a),2),int(b),round(float(p),2),int(s)) for a,b,p,s in zip(tc,vc["command"],vc["param1"],vc["source_system"])][:40])
b=d[("battery_status",0)]; tb=T("battery_status"); print("battery V every 15 s:",[(int(x),round(float(I(x,tb,b["voltage_v"])),2)) for x in range(0,int(tb[-1]),15)],"mAh used",round(float(b["discharged_mah"][-1]),0),"amps max",round(float(b["current_a"].max()),1))
