# The lens's tilt from upright edges (door and window frames), a second way beside horizon.py's level lines. usage: verticals.py VIDEO STEP_S [FROM TO]
# Prints the tilt against the world; the Pixhawk's nose angle at that moment is taken off by the caller or from attitude.npz (today's flight).
import cv2,sys,numpy as np
F=979.8; f=sys.argv[1]; step=float(sys.argv[2]); lo,hi=(float(x) for x in (sys.argv[3:5] if len(sys.argv)>4 else (0,1e9))); cap=cv2.VideoCapture(f); lsd=cv2.createLineSegmentDetector(); rng=np.random.default_rng(1); out=[]; nxt=lo; t0=None
fly="2026-12-20" in f
if fly:
    D="G:/DroneProject/sim/flights/real/field_2026-12-20_follow/"; a=np.load(D+"attitude.npz"); z=np.load(D+"video_measured.npz"); T=z["pts"]-z["pts"][0]
i=-1
while True:
    if not cap.grab(): break
    i+=1; ms=cap.get(cv2.CAP_PROP_POS_MSEC)/1000; t0=ms if t0 is None else t0; t=T[i] if fly else ms-t0
    if t<nxt or t>hi: continue
    nxt=t+step; im=cv2.cvtColor(cap.retrieve()[1],cv2.COLOR_BGR2GRAY); L=lsd.detect(im)[0]
    if L is None: continue
    L=L[:,0]; n=np.hypot(L[:,2]-L[:,0],L[:,3]-L[:,1]); ang=np.degrees(np.arctan2(L[:,2]-L[:,0],L[:,3]-L[:,1])); ang=(ang+90)%180-90; k=(n>75)&(np.abs(ang)<28); L,n=L[k],n[k]
    if len(L)<7: continue
    # each edge and the lens make a plane; the world's up lies in all of them: least spread of up . normal
    A=np.c_[(L[:,0]-480)/F,(L[:,1]-640)/F,np.ones(len(L))]; B=np.c_[(L[:,2]-480)/F,(L[:,3]-640)/F,np.ones(len(L))]; N=np.cross(A,B); N/=np.linalg.norm(N,axis=1)[:,None]; best=(0,None)
    for _ in range(300):
        j=rng.choice(len(N),2,False); g=np.cross(N[j[0]],N[j[1]]); q=np.linalg.norm(g)
        if q<.02: continue
        r=np.abs(N@(g/q))<np.sin(np.radians(.5)); s=n[r].sum()
        if s>best[0]: best=(s,r)
    r=best[1]
    if r is None or r.sum()<6 or n[r].sum()<900: continue
    x=(L[r][:,0]+L[r][:,2])/2
    if np.ptp(x)<330: continue                       # edges close together say nothing about the tilt
    w=n[r][:,None]*N[r]; g=np.linalg.svd(w)[2][2]; g=g if g[1]>0 else -g       # down, in the lens's axes: right, down, ahead
    tilt=np.degrees(np.arcsin(np.clip(g[2],-1,1))); roll=np.degrees(np.arctan2(g[0],g[1])); p=np.degrees(np.interp(t+46.84,a["t"],a["pitch"])) if fly else np.nan
    out.append((t,tilt,roll,r.sum(),p))
o=np.array(out); print(f.split("/")[-1],"pictures used",len(o))
for q in np.array_split(o,min(10,max(1,len(o)//5))): print("  %5.0f-%3.0f s: lens %.1f down (half %.1f to %.1f), rolled %.1f, %d pictures"%(q[0,0],q[-1,0],np.median(q[:,1]),*np.percentile(q[:,1],[25,75]),np.median(q[:,2]),len(q))+("; against the Pixhawk's level %+.1f"%np.median(-q[:,1]-q[:,4]) if fly else ""))
if fly: v=-o[:,1]-o[:,4]; print("all against the Pixhawk's level: %+.1f (half %.1f to %.1f)"%(np.median(v),*np.percentile(v,[25,75])))
