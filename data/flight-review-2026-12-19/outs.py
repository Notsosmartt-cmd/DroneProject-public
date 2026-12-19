import glob,numpy as np
from pyulog import ULog
for nm,f in (("December 14, flight 34",glob.glob("G:/DroneProject/data/flight-review-2026-12-14/**/log_34.ulg",recursive=True)[0]),("today, patio","G:/DroneProject/sim/flights/real/field_2026-12-19_spin2/flight.ulg")):
    u=ULog(f,["actuator_motors","actuator_outputs","vehicle_torque_setpoint","vehicle_thrust_setpoint"]); d={(x.name,x.multi_id):x.data for x in u.data_list}; m=d[("actuator_motors",0)]; c=np.nan_to_num(np.array([m[f"control[{i}]"] for i in range(4)])); tm=m["timestamp"].astype(float)
    F=u.initial_parameters; print(nm,"| outputs set to motors:",[F.get(f"PWM_AUX_FUNC{i}") for i in(1,2,3,4)],"board turned",F["SENS_BOARD_ROT"],"reversed",F.get("CA_R_REV"),"curve",F.get("THR_MDL_FAC"),"airframe",F.get("SYS_AUTOSTART"))
    for k,x in d.items():
        if k[0]!="actuator_outputs" or x["output[0]"].std()<5: continue
        to=x["timestamp"].astype(float); n=0; err=[[] for _ in range(4)]
        for i,t in enumerate(to):
            j=np.argmin(abs(tm-t))
            if abs(tm[j]-t)>4000 or c[:,j].max()<.2: continue       # the same control step only
            n+=1
            for a,mo in enumerate((3,0,1,2)): err[a].append(x[f"output[{a}]"][i]-(1100+800*c[mo,j]))
        print("   instance",k[1],"same-moment pairs",n,"; output minus expected, median us (AUX1 rear right, AUX2 front right, AUX3 rear left, AUX4 front left):",[round(float(np.median(e))) if e else None for e in err],"spread",[round(float(np.std(e))) if e else None for e in err])
    tq=d[("vehicle_torque_setpoint",0)]; th=d[("vehicle_thrust_setpoint",0)]; X=np.array([np.interp(tm,tq["timestamp"].astype(float),tq[f"xyz[{i}]"]) for i in range(3)]+[-np.interp(tm,th["timestamp"].astype(float),th["xyz[2]"])]); ok=(c.min(0)>.05)&(c.max(0)<.95)
    print("   share each order takes from (roll right, nose up, turn right, lift):",{n:np.linalg.lstsq(X[:,ok].T,c[i,ok],rcond=None)[0].round(2).tolist() for i,n in enumerate(("FR","RL","FL","RR"))})
