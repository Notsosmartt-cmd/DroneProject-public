# The orders of today's two run-ups put through what each motor did to the drone in the air on 14 December (turning acceleration for each order squared).
import numpy as np
from compare import ld
E=np.array([[-61.6,48.4,117.9,-101.5],[16.1,-.5,28.8,-47.6]])   # roll right, pitch up; FR RL FL RR, rad/s2, compare.py
L=80.0; S=np.array([[-L,L,L,-L]])                                 # the same with four equal motors
H={"all four lift":[1,1,1,1],"front left gives nothing":[1,1,0,1],"front left pushes down":[1,1,-.4,1],"both left push down (swapped pair)":[1,-.4,-.4,1],"both front push down":[-.4,1,-.4,1],"all four push down":[-.4]*4}
for n in("rotated","spin2"):
    g,tm,c,ta,R,P,Y,tw,W,tp,z=ld(f"G:/DroneProject/sim/flights/real/field_2026-12-19_{n}/flight.ulg"); s=tm[np.argmax(c.mean(0)>.03)]
    for a,b in((1.3,1.6),(1.6,1.9)):
        C=np.array([np.interp(np.linspace(s+a,s+b,20),tm,x).mean() for x in c]); k=(tw>s+a)&(tw<s+b); rr=np.degrees(np.polyfit(tw[k],W[0][k],1)[0]); d=np.interp(s+b,ta,R)-np.interp(s+a,ta,R)
        print(n,"%.1f-%.1f s orders FR RL FL RR"%(a,b),C.round(2),"| really: leaned %+.1f deg, %+.0f deg/s2"%(d,rr))
        for h,m in H.items(): print("     %-36s turning push: measured motors %+5.0f, equal motors %+5.0f rad/s2 (minus = to the left); share of hover lift %.2f"%(h,E[0]@(C**2*m),S[0]@(C**2*m),(C**2*m).sum()/(4*.59**2)))
