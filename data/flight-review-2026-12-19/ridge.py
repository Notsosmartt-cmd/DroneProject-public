import sys,numpy as np
sys.argv=["x"]; src=open("scratch/cal.py").read().split("def line")[0]; exec(src)
for n in("spin2","nolift"):
    c,tm,t,G,b,tb=rd(f"G:/DroneProject/sim/flights/real/field_2026-12-19_{n}/flight.ulg"); fs=1/np.median(np.diff(t)); print(n,"| time, orders FR RL FL RR | strongest hum lines, Hz as folded (share of the strongest)")
    for a in list(np.arange(1.2,3.3,.2))+([8.5,10.5,14.5,18.5,22.5,24.2] if n=="nolift" else [3.6,4.0,9.2,9.6]):
        w=.4; g=np.arange(a-w/2,a+w/2,1/fs); P=0
        for x in G: y=np.interp(g,t,x); y=y-np.polyval(np.polyfit(g,y,1),g); P=P+np.abs(np.fft.rfft(y*np.hanning(len(g)),2048))**2
        f=np.fft.rfftfreq(2048,1/fs); k=(f>12); F,Q=f[k],P[k]; pk=[]
        for i in np.argsort(Q)[::-1]:
            if all(abs(F[i]-q)>7 for q,_ in pk): pk.append((F[i],Q[i]/Q.max()))
            if len(pk)==4: break
        j=(tm>a-w/2)&(tm<a+w/2); print("  %5.1f s %s | %s"%(a,c[:,j].mean(1).round(2),"  ".join("%.0f (%.2f)"%q for q in pk)))
