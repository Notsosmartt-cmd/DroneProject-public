# How well the first real follow went: the Pi's own record against the Pixhawk's log. Pi time = log time + 42.63 s. Local metres only.
import csv,math,collections,json,numpy as np
from pyulog import ULog
D="G:/DroneProject/sim/flights/real/field_2026-12-20_follow/"; R=list(csv.DictReader(open(D+"run_20261219_211732.csv"))); V=list(csv.DictReader(open(D+"run_20261219_211732_vision.csv")))
def c(rows,k):
    o=[]
    for r in rows:
        try:o.append(float(r[k]))
        except:o.append(np.nan)
    return np.array(o)
t=c(R,"t_s"); A=lambda k:c(R,k); F=(t>=62.85)&(t<156.85); G=(t>=73)&(t<156.85); st=np.array([r["state"] for r in R])
print("follow %.0f s; states:"%(156.85-62.85),{k:round(float(np.mean(st[F]==k))*100,1) for k in set(st[F])})
rg,fr,gr,hr,sh=A("range_m"),A("follow_range_m"),A("ground_range_m"),A("height_range_m"),A("shoulders") if "shoulders" in R[0] else None
src=np.array([r["range_source"] for r in R])
for n,x in(("used by the follow",fr),("from the ground line",gr),("from the body's height",hr)): y=x[G]; y=y[~np.isnan(y)]; print("distance %-24s median %.1f, 10%% %.1f, 90%% %.1f, nearest %.1f; in 1.8-3.2 m %.0f%%"%(n,np.median(y),*np.percentile(y,[10,90]),y.min(),100*np.mean((y>1.8)&(y<3.2))))
print("source of the distance:",{k:"%.0f%%"%(100*np.mean(src[G]==k)) for k in set(src[G])})
k=G&(src=="shoulders"); 
for a,b in((73,100),(100,125),(125,157)):
    q=k&(t>=a)&(t<b); print("  %d-%d s: shoulders / ground %.2f, shoulders / body %.2f, ground/body %.2f"%(a,b,np.nanmedian(rg[q]/gr[q]),np.nanmedian(rg[q]/hr[q]),np.nanmedian(gr[q]/hr[q])))
# stretches out of the band, by the ground line smoothed over 0.5 s
def out(x,lo,hi,tt):
    ok=~np.isnan(x); z=np.interp(tt,tt[ok],x[ok]); w=10; z=np.convolve(z,np.ones(w)/w,"same"); res=[]; s=None
    for i,v in enumerate(z):
        o=v<lo or v>hi
        if o and s is None:s=i
        if not o and s is not None: res.append((round(float(tt[s]),1),round(float(tt[i]-tt[s]),1),round(float(z[s:i].max() if z[s:i].mean()>hi else z[s:i].min()),1))); s=None
    return [r for r in res if r[1]>1]
print("out of 1.8-3.2 m for over 1 s (start, seconds, farthest):",out(gr[G],1.8,3.2,t[G]))
n,e=A("north_m"),A("east_m"); ok=F&~np.isnan(n); L=np.hypot(np.diff(n[ok]),np.diff(e[ok])).sum(); far=np.hypot(n[ok]-n[ok][0],e[ok]-e[ok][0]).max(); print("flown %.0f m, farthest from the follow's start %.1f m"%(L,far)); p=A("pitch_deg")[F]; print("nose angle in follow: 5%% %.0f, 95%% %.0f, most %.0f / %.0f"%(*np.nanpercentile(p,[5,95]),np.nanmin(p),np.nanmax(p)))
fw=A("forward_cmd_m_s")[F]; print("forward order: at the 2.5 limit %.0f%%, hard back (<-1) %.0f%%; changes of sign %d"%(100*np.mean(fw>=2.45),100*np.mean(fw<-1),np.sum(np.diff(np.sign(fw[np.abs(fw)>.3]))!=0)))
h=A("alt_m"); cam=A("cam_height_pic_m"); b=A("alt_bias_est_m"); print("height bias limit (2.0) reached %.0f%% of the follow, first at %.1f s"%(100*np.mean(b[F]<=-1.995),t[F][np.argmax(b[F]<=-1.995)]))
# vision
vt=c(V,"t_s"); vf=(vt>=62.85)&(vt<156.85); dt=np.diff(c(V,"stamp_s")[vf]); print("pictures/s %.1f; gap worst %.2f s; delay to answer median %.0f ms, 95%% %.0f"%(1/np.median(dt),dt.max(),*[1000*x for x in np.percentile((c(V,"done_s")-c(V,"stamp_s"))[vf],[50,95])]))
print("wearer seen %.1f%% of pictures"%(100*np.mean(c(V,"locked_seen")[vf]>0)),"people in view",collections.Counter(c(V,"n_det")[vf].astype(int)),"locked ids",collections.Counter(c(V,"locked_id")[vf].astype(int)).most_common(8)); print("events",[(v["t_s"],v["event"]) for v,q in zip(V,vf) if q and v["event"] not in("","-","none")][:30]); i=np.flatnonzero(vf)[600]; print({k:V[i][k] for k in("identity_ms","evidence","tracks","shoulders")})
# the Pixhawk
u=ULog(D+"log_40.ulg"); d={}
for x in u.data_list: d.setdefault((x.name,x.multi_id),x.data)
s0=float(u.start_timestamp); T=lambda n,i=0:(d[(n,i)]["timestamp"]-s0)/1e6
g=d[("sensor_gps",0)]; print("GPS: speed error %.2f-%.2f (median %.2f), place %.1f-%.1f m, satellites %d-%d"%(g["s_variance_m_s"].min(),g["s_variance_m_s"].max(),np.median(g["s_variance_m_s"]),g["eph"].min(),g["eph"].max(),g["satellites_used"].min(),g["satellites_used"].max()))
lp=d[("vehicle_local_position",0)]; tl=T("vehicle_local_position"); sp=d[("vehicle_local_position_setpoint",0)]; ts=T("vehicle_local_position_setpoint"); q=(tl>21)&(tl<114); v=np.hypot(lp["vx"],lp["vy"]); print("speed flown: most %.1f m/s, typical %.1f; behind the order by %.2f m/s typically"%(v[q].max(),np.median(v[q]),np.median(np.hypot(lp["vx"][q]-np.interp(tl[q],ts,sp["vx"]),lp["vy"][q]-np.interp(tl[q],ts,sp["vy"])))))
ba=d[("vehicle_air_data",0)]; tb=T("vehicle_air_data"); al=g["altitude_msl_m"]; tg=T("sensor_gps"); B=lambda a,b:np.median(ba["baro_alt_meter"][(tb>a)&(tb<b)]); S=lambda a,b:np.median(al[(tg>a)&(tg<b)])
print("height change from the ground before take-off, barometer / GPS:",[(x,round(float(B(x,x+3)-B(-.3,.8)),1),round(float(S(x,x+3)-S(-.5,.8)),1)) for x in(8,15,25,35,45,55,65,75,85,95,105,111,118)])
m=d[("actuator_motors",0)]; tm=T("actuator_motors"); q=(tm>21)&(tm<114); C=np.array([m["control[%d]"%i][q] for i in range(4)]); print("motor orders mean",C.mean(1).round(2),"95%",np.percentile(C,95,axis=1).round(2),"at full %.1f%%"%(100*np.mean(C.max(0)>.98)))
bt=d[("battery_status",0)]; tt=T("battery_status"); q=(tt>21)&(tt<114); cu,vo=bt["current_a"],bt["voltage_v"]; k,z=np.polyfit(cu[q],vo[q]+(tt[q]-60)*0,1); print("current mean %.1f A, 95%% %.1f; volts per amp %.3f; remaining said %.2f -> %.2f; V at the end %.2f at %.1f A"%(cu[q].mean(),np.percentile(cu[q],95),k,bt["remaining"][0],bt["remaining"][-1],vo[-1],cu[-1]),{n:u.initial_parameters.get(n) for n in("BAT1_CAPACITY","BAT1_V_EMPTY","BAT1_V_CHARGED","BAT1_R_INTERNAL","BAT_LOW_THR","BAT_CRIT_THR","BAT_EMERGEN_THR","COM_LOW_BAT_ACT","BAT1_N_CELLS","MPC_THR_HOVER")})
