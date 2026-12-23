# The Pi's clock against the Pixhawk's log, from the nose angle both recorded (the mode change used at first reaches the Pi up to a second late). Writes attitude.npz and path.npz on the Pi's clock.
import csv,numpy as np
from pyulog import ULog
B="G:/DroneProject/sim/flights/real/"
for D,log,run,lo,hi,old,*nm in((B+"field_2026-12-20_follow/","log_40.ulg","run_20261219_211732.csv",64,156,42.63),(B+"field_2026-12-20_pole/","log_41.ulg","run_20261219_213742.csv",96,176,75.03),(B+"field_2026-12-20_fix/","log_42.ulg","run_20261219_235048.csv",21,58,0.0),(B+"field_2026-12-21_fix2/","log_43.ulg","run_20261220_012735.csv",116,195,94.8),
                       (B+"field_2026-12-21_far/","log_44.ulg","run_20261220_084512.csv",47,166,25.1,"attitude_44.npz","path_44.npz"),(B+"field_2026-12-21_far/","log_45.ulg","run_20261220_084813.csv",19,99,-3.3,"attitude_45.npz","path_45.npz")):
    u=ULog(D+log); d={(x.name,x.multi_id):x.data for x in u.data_list}; s=float(u.start_timestamp); T=lambda n:(d[(n,0)]["timestamp"]-s)/1e6; a=d[("vehicle_attitude",0)]; w,x,y,q=[a["q[%d]"%i] for i in range(4)]; p=np.arcsin(np.clip(2*(w*y-q*x),-1,1)); ro=np.arctan2(2*(w*x+y*q),1-2*(x*x+y*y)); ta=T("vehicle_attitude")
    R=[r for r in csv.DictReader(l for l in open(D+run,encoding='utf-8',errors='replace') if '\0' not in l)]; g=lambda k:np.array([float(r[k]) if r[k] not in("","nan") else np.nan for r in R]); t,pp,al=g("t_s"),g("pitch_deg"),g("alt_m"); l=d[("vehicle_local_position",0)]; tl=T("vehicle_local_position")
    def fit(v,tt,vv,a,b):
        k=(t>a)&(t<b)&np.isfinite(v); return min((np.median(np.abs((v[k]-np.interp(t[k]-o,tt,vv))-np.median(v[k]-np.interp(t[k]-o,tt,vv)))),o) for o in np.arange(old-2,old+2,.01))
    f=fit(pp,ta,np.degrees(p),lo,hi); m=(lo+hi)/2; print(log,"offset by the nose angle %.2f (left over %.2f deg; first half %.2f, second %.2f); by the height %.2f; used before %.2f"%(f[1],f[0],fit(pp,ta,np.degrees(p),lo,m)[1],fit(pp,ta,np.degrees(p),m,hi)[1],fit(al,tl,-l["z"],lo,hi)[1],old)); o=f[1]
    nm=nm or ["attitude.npz","path.npz"]; np.savez(D+nm[0],t=ta+o,pitch=p,roll=ro); np.savez(D+nm[1],t=tl+o,n=l["x"],e=l["y"],z=l["z"],vn=l["vx"],ve=l["vy"],vz=l["vz"],yaw=l["heading"])
