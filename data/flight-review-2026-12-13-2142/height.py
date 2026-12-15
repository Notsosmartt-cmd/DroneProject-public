from show import *
from scipy.integrate import cumulative_trapezoid
for t0 in (1.9,2,2.1):
 m=(a.t>=t0)&(a.t<=3.46)
 t=a.t[m];v=a.up[m];h=cumulative_trapezoid(v,t,initial=0)
 print(t0,h.max(),h[-1],(h-h[-1]*(t-t[0])/(t[-1]-t[0])).max())
for i in range(12,18):
 b=load(i)
 from pyulog import ULog
 u=ULog(f'log_{i}.ulg')
 print(i,(u.start_timestamp/1e6+25.45),[m.message for m in u.logged_messages if 'fail' in m.message.lower() and 'Preflight' not in m.message][:3],u.initial_parameters['BAT1_V_CHARGED'])
