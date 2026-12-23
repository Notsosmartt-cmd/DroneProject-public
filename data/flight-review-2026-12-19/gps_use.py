# Tonight's flight: what GPS gave the Pixhawk, and how far it would have drifted on its motion sensors alone. Local metres only, no position.
import numpy as np
from pyulog import ULog
u=ULog("G:/DroneProject/sim/flights/real/field_2026-12-19_flew/log_39.ulg"); d={}
for x in u.data_list: d.setdefault((x.name,x.multi_id),x.data)
st=float(u.start_timestamp); T=lambda k:(d[k]["timestamp"]-st)/1e6; I=np.interp; pr=u.initial_parameters
print("settings:",{k:pr[k] for k in("EKF2_GPS_CTRL","EKF2_HGT_REF","EKF2_OF_CTRL","EKF2_EV_CTRL","EKF2_RNG_CTRL","EKF2_BARO_CTRL","EKF2_MAG_TYPE","SYS_HAS_NUM_OF","SYS_HAS_NUM_DIST")})
f=d[("estimator_status_flags",0)]; t=T(("estimator_status_flags",0)); k=(t>3)&(t<45); print("share of the flight each source was in use:",{n:round(float(np.mean(f[n][k])),2) for n in("cs_gnss_pos","cs_gnss_vel","cs_gps_hgt","cs_baro_hgt","cs_mag_hdg","cs_mag_3d","cs_opt_flow","cs_ev_vel","cs_rng_hgt","cs_inertial_dead_reckoning") if n in f})
for n in("estimator_aid_src_gnss_pos","estimator_aid_src_gnss_vel"):
    x=d[(n,0)]; t=T((n,0)); k=(t>5)&(t<40); inn=np.hypot(x["innovation[0]"][k],x["innovation[1]"][k]); print(n[21:],"readings used %.0f%%, correction offered each time: typical %.2f, most %.2f"%(100*np.mean(x["fused"][k]),np.median(inn),inn.max()),"| trust (its own error) %.2f"%np.sqrt(np.median(x["observation_variance[0]"][k])))
g=d[("sensor_gps",0)]; t=T(("sensor_gps",0)); k=(t>8)&(t<38); lp=d[("vehicle_local_position",0)]; tl=T(("vehicle_local_position",0)); v=np.hypot(g["vel_n_m_s"][k]-I(t[k],tl,lp["vx"]),g["vel_e_m_s"][k]-I(t[k],tl,lp["vy"])); print("GPS speed against the blended speed: typical difference %.2f m/s; speeds flown typical %.2f, most %.2f m/s"%(np.median(v),np.median(np.hypot(lp["vx"],lp["vy"])[(tl>8)&(tl<38)]),np.hypot(lp["vx"],lp["vy"])[(tl>8)&(tl<38)].max()))
# alone: accelerations turned to the ground frame, from the same speed and place; the sensor's error learned in the 8 s before, as the estimator would have
a=d[("vehicle_acceleration",0)]; ta=T(("vehicle_acceleration",0)); q=d[("vehicle_attitude",0)]; tq=T(("vehicle_attitude",0)); Q=np.array([I(ta,tq,q["q[%d]"%i]) for i in range(4)]); Q/=np.linalg.norm(Q,axis=0); w,x,y,z=Q; A=np.array([a["xyz[%d]"%i] for i in range(3)])
N=np.array([(1-2*(y*y+z*z))*A[0]+2*(x*y-w*z)*A[1]+2*(x*z+w*y)*A[2],2*(x*y+w*z)*A[0]+(1-2*(x*x+z*z))*A[1]+2*(y*z-w*x)*A[2]]); R=[]
for s in np.arange(16,34,1.):
    b=[]
    for i,n in enumerate(("vx","vy")):
        k=(ta>s-8)&(ta<s); dv=I(s,tl,lp[n])-I(s-8,tl,lp[n]); b.append((np.trapezoid(N[i][k],ta[k])-dv)/8)
    k=(ta>=s)&(ta<s+12); tt=ta[k]-s; e=[]
    for i,(n,p) in enumerate((("vx","x"),("vy","y"))):
        ac=N[i][k]-b[i]; vv=I(s,tl,lp[n])+np.concatenate([[0],np.cumsum((ac[1:]+ac[:-1])/2*np.diff(tt))]); pp=I(s,tl,lp[p])+np.concatenate([[0],np.cumsum((vv[1:]+vv[:-1])/2*np.diff(tt))]); e.append((vv-I(ta[k],tl,lp[n]),pp-I(ta[k],tl,lp[p])))
    R.append([[np.hypot(I(q_,tt,e[0][j]),I(q_,tt,e[1][j])) for q_ in(1,2,3,5,8,11)] for j in(0,1)])
R=np.array(R); print("without GPS, motion sensors alone, after 1 2 3 5 8 11 s (middle of 18 starts):"); print("   speed wrong by m/s",np.median(R[:,0],0).round(2),"worst",R[:,0].max(0).round(2)); print("   place wrong by m  ",np.median(R[:,1],0).round(1),"worst",R[:,1].max(0).round(1))
b=d[("vehicle_air_data",0)]; tb=T(("vehicle_air_data",0)); print("barometer height, before the start and after the landing: %.2f m apart"%(np.median(b["baro_alt_meter"][tb>47.5])-np.median(b["baro_alt_meter"][tb<.8])))
