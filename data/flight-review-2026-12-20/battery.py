# What set off the battery warnings of flight 40: the Pixhawk's own charge figure, voltage, current and warning level over time.
import numpy as np
from pyulog import ULog
R="G:/DroneProject/sim/flights/real/"
for name,f in(("2026-12-19 18:04",R+"field_2026-12-19_flew/log_39.ulg"),("2026-12-20 12:33",R+"field_2026-12-20_follow/log_40.ulg")):
    u=ULog(f); b=next(x for x in u.data_list if x.name=="battery_status" and x.multi_id==0).data; t=(b["timestamp"]-float(u.start_timestamp))/1e6
    print(name,"| fields",[k for k in b if k not in("timestamp",) and "cell" not in k][:40] if "20 12" in name else ""); j=np.r_[0,np.flatnonzero(np.diff(b["warning"])!=0)+1]; print(" warning level changes (1 low, 2 critical, 3 emergency):",[(round(float(t[a]),1),int(b["warning"][a]),"%.0f%% left"%(100*b["remaining"][a]),"%.2f V"%b["voltage_v"][a],"%.1f A"%b["current_a"][a]) for a in j])
    for x in range(0,int(t[-1])+1,10): i=np.searchsorted(t,x+.5); i=min(i,len(t)-1); q=(t>=x)&(t<x+10); print("  %3d s: says %3.0f%% left, %.2f V, %.1f A, counted %3.0f mAh, resistance it reckons %s"%(x,100*b["remaining"][i],np.median(b["voltage_v"][q]),np.median(b["current_a"][q]),b["discharged_mah"][i],round(float(b["internal_resistance_estimate"][i]),4) if "internal_resistance_estimate" in b else "-"))
    print("  last two seconds:",[(round(float(a),1),round(float(v),2),round(float(c),1),round(float(r),2)) for a,v,c,r in zip(t[-12:],b["voltage_v"][-12:],b["current_a"][-12:],b["remaining"][-12:])][::3])
    P=u.initial_parameters; print("  settings",{k:(round(v,3) if isinstance(v,float) else v) for k,v in P.items() if k.startswith(("BAT_","BAT1_")) or k in("COM_ARM_BAT_MIN","COM_LOW_BAT_ACT")})
    for m in u.logged_messages:
        if "atter" in m.message: print("  said %.1f s: %s"%((m.timestamp-float(u.start_timestamp))/1e6,m.message))
