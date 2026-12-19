"""Was the front left motor turning while it was ordered to full and the drone sat still? The hum each motor leaves in the motion sensor, folded into
0 to half the logging rate (wiki H17). A line that stays put while only the front left order stays put is that motor's. python hum.py LOG T0 T1"""
import sys,numpy as np
from pyulog import ULog
u=ULog(sys.argv[1]); d={}
for x in u.data_list: d.setdefault((x.name,x.multi_id),x.data)
m=d[("actuator_motors",0)]; st=float(u.start_timestamp); tm=(m["timestamp"]-st)/1e6; c=np.nan_to_num(np.array([m[f"control[{i}]"] for i in range(4)])); s=tm[np.argmax(c.mean(0)>.03)]
sc=d[("sensor_combined",0)]; t=(sc["timestamp"]-st)/1e6-s; fs=1/np.median(np.diff(t)); print("samples a second %.1f, gaps max %.0f ms"%(fs,1000*np.diff(t).max()))
G=np.array([sc[f"accelerometer_m_s2[{i}]"] for i in range(3)]+[10*sc[f"gyro_rad[{i}]"] for i in range(3)])
def spec(a,b):
    g=np.arange(a,b,1/fs); P=0
    for x in G:
        y=np.interp(g,t,x); y=y-np.mean(y); n=256; w=np.hanning(n); seg=[np.abs(np.fft.rfft(w*(y[i:i+n]-y[i:i+n].mean())))**2 for i in range(0,len(y)-n+1,n//2)]
        if not seg: return None,None
        P=P+np.mean(seg,0)/(w**2).sum()
    return np.fft.rfftfreq(256,1/fs),P
W=[(-1.2,0.0,"before the motors"),(37,41,"after the kill")]+[(a,a+2,"") for a in np.arange(8,24,2.)]+[(31,33,""),(34,36,"")]
for a,b,n in W:
    f,P=spec(a,b)
    if f is None: print(a,b,n,"too short"); continue
    k=f>4; o=np.argsort(P[k])[::-1]; pk=[]
    for i in o:
        if all(abs(f[k][i]-q)>3 for q,_ in pk): pk.append((f[k][i],P[k][i]))
        if len(pk)==4: break
    j=(tm-s>a)&(tm-s<b); print("%5.1f-%4.1f s %-18s orders FR RL FL RR %s | shaking %.3f | strongest lines, Hz (strength): %s"%(a,b,n,c[:,j].mean(1).round(2) if j.any() else "-",np.sqrt(P[k].mean()),"  ".join("%.0f (%.2f)"%q for q in pk)))
for k,x in d.items():
    if k[0]=="vehicle_imu_status":
        q=(x["timestamp"]-st)/1e6-s; print("sensor",k[1],{n:[round(float(np.mean(x[v][(q>a)&(q<b)])),4) if ((q>a)&(q<b)).any() else None for a,b in((-2,0),(9,23),(37,41))] for n,v in (("shaking of the accelerometer before/full order/after","accel_vibration_metric"),("gyro","gyro_vibration_metric")) if v in x})
b=d[("battery_status",0)]; q=(b["timestamp"]-st)/1e6-s; print("amps: before %.2f, 9-23 s %.2f, after the kill %.2f"%tuple(np.mean(b["current_a"][(q>a)&(q<z)]) for a,z in((-1.2,-.4),(9,23),(37,41))))
