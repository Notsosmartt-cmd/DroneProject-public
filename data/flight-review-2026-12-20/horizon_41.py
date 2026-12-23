# Where the true horizon is in the clean video: level lines on houses (siding, eaves, fences) that run away from the lens meet in a point on the horizon.
# Gives the lens's angle against the Pixhawk's level, with nothing of the node's height, distance or camera angle in it. Pi time = log time + 42.63 s.
import cv2,numpy as np
D="G:/DroneProject/sim/flights/real/field_2026-12-20_pole/"; import subprocess; t=np.array(sorted(float(v.strip().strip(",")) for v in subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","packet=pts_time","-of","csv=p=0",D+"002_20261219_213856/clear.ts"],capture_output=True,text=True).stdout.split() if v.strip().strip(","))); t=t-t[0]+80.10; a=np.load(D+"attitude.npz"); ta,pit,rol=a["t"],a["pitch"],a["roll"]      # from log_40.ulg, vehicle_attitude
F=979.8; rng=np.random.default_rng(1); cap=cv2.VideoCapture(D+"002_20261219_213856/clear.ts"); lsd=cv2.createLineSegmentDetector(); out=[]
i=-1
while True:
    ok,im=cap.read(); i+=1
    if not ok: break
    if i%2 or not 96<t[i]<178: continue
    L=lsd.detect(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY))[0]
    if L is None: continue
    L=L[:,0]; n=np.hypot(L[:,2]-L[:,0],L[:,3]-L[:,1]); L=L[n>70]; n=n[n>70]
    ang=np.degrees(np.arctan2(L[:,3]-L[:,1],L[:,2]-L[:,0])); ang=(ang+90)%180-90; k=(np.abs(ang)>4)&(np.abs(ang)<62); L,n=L[k],n[k]
    if len(L)<14: continue
    p1=np.c_[L[:,:2],np.ones(len(L))]; p2=np.c_[L[:,2:],np.ones(len(L))]; l=np.cross(p1,p2); m=(L[:,:2]+L[:,2:])/2; dr=(L[:,2:]-L[:,:2])/n[:,None]; best=(0,None)
    for _ in range(400):
        j=rng.choice(len(L),2,False); v=np.cross(l[j[0]],l[j[1]])
        if abs(v[2])<1e-9: continue
        v=v[:2]/v[2]; e=v-m; r=np.abs(e[:,0]*dr[:,1]-e[:,1]*dr[:,0])/np.hypot(e[:,0],e[:,1]); g=r<np.sin(np.radians(1.2)); s=n[g].sum()
        if s>best[0]: best=(s,g)
    g=best[1]
    if g is None or g.sum()<12 or np.ptp(np.degrees(np.arctan2(dr[g,1],dr[g,0])) if 0 else np.degrees(np.arctan(dr[g,1]/dr[g,0])))<14: continue
    A=np.c_[dr[g,1],-dr[g,0]]*n[g][:,None]; v=np.linalg.lstsq(A,(A*m[g]).sum(1),rcond=None)[0]
    if abs(v[0])>6000 or not -900<v[1]<1900: continue
    P,Ro=np.interp(t[i],ta,pit),np.interp(t[i],ta,rol); X,Y=(v[0]-480)/F,(v[1]-640)/F      # ray x right, y down, 1 ahead; take out the roll, then the elevation along the axis
    Yr=X*np.sin(Ro)+Y*np.cos(Ro)         # down part once level in roll
    Xr=X*np.cos(Ro)-Y*np.sin(Ro)
    tilt=np.degrees(np.arctan(Yr))       # the horizon is this far under the axis: the lens looks up by it
    out.append((t[i],tilt-np.degrees(P),g.sum(),v[0],v[1],np.degrees(P),np.degrees(Ro)))
o=np.array(out); print("pictures with a clear meeting point:",len(o))
for lo,hi in((96,104),(104,112),(112,118),(118,123),(123,130),(130,150),(150,178)):
    k=(o[:,0]>=lo)&(o[:,0]<hi)
    if k.sum()>4: print(" %d-%d s: the lens against the Pixhawk's level: middle %+.1f deg (half of them %.1f to %.1f), %d pictures"%(lo,hi,np.median(o[k,1]),*np.percentile(o[k,1],[25,75]),k.sum()))
s=o[:,2]>=25; print("all: %+.1f; with 25 lines and more: %+.1f (%.1f to %.1f, %d); the program assumes -11.62"%(np.median(o[:,1]),np.median(o[s,1]),*np.percentile(o[s,1],[25,75]),s.sum())); np.save(D+"horizon.npy",o)
