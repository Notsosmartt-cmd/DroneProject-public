# What a healthy motor hums at: the line that follows the orders in the steady parts of the good hovers, unfolded with three guesses of the true speed.
import sys,glob,numpy as np
from pyulog import ULog
sys.path.insert(0,"G:/DroneProject/data/flight-review-2026-12-19")
def rd(f):
    u=ULog(f,["actuator_motors","sensor_combined","battery_status"]); d={x.name:x.data for x in u.data_list if x.multi_id==0}; st=float(u.start_timestamp); m=d["actuator_motors"]; tm=(m["timestamp"]-st)/1e6; c=np.nan_to_num(np.array([m[f"control[{i}]"] for i in range(4)])); s=tm[np.argmax(c.mean(0)>.03)]; sc=d["sensor_combined"]; t=(sc["timestamp"]-st)/1e6-s; return c,tm-s,t,np.array([sc[f"accelerometer_m_s2[{i}]"] for i in range(3)]),d["battery_status"],(d["battery_status"]["timestamp"]-st)/1e6-s
def line(t,G,a,b):
    fs=1/np.median(np.diff(t)); g=np.arange(a,b,1/fs); n=len(g)//2*2; P=0
    for x in G: y=np.interp(g,t,x)[:n]; y=y-np.polyval(np.polyfit(g[:n],y,1),g[:n]); P=P+np.abs(np.fft.rfft(y*np.hanning(n),4096))**2
    f=np.fft.rfftfreq(4096,1/fs); k=f>8; return f[k][np.argmax(P[k])],fs
c,tm,t,G,b,tb=rd("G:/DroneProject/sim/flights/real/field_2026-12-19_nolift/flight.ulg")
print("run-up of today's last flight: front pair alike, rear pair alike")
for a in np.arange(.3,1.7,.2):
    f,fs=line(t,G,a,a+.35); j=(tm>a)&(tm<a+.35); print("%.1f s orders %s line %.0f Hz, could be %s thousand turns a minute"%(a,c[:,j].mean(1).round(2),f," / ".join("%.1f"%(60*x/1000) for x in (f,fs-f,fs+f,2*fs-f))))
f,fs=line(t,G,9,23); V=float(np.mean(b["voltage_v"][(tb>9)&(tb<23)])); print("front left at full, 9 to 23 s: %.1f Hz, could be %s thousand a minute; %.1f V x 2000 = %.1f thousand without any load"%(f," / ".join("%.1f"%(60*x/1000) for x in (f,fs-f,fs+f,2*fs-f)),V,2*V))
