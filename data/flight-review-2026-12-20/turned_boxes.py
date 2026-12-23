# Are the drone's boxes too high because of the way the detector was turned? The clean pictures turned as the sensor sees them, squeezed to 640, through both turned models on the PC.
import cv2,numpy as np
from ultralytics import YOLO
D="G:/DroneProject/sim/flights/real/field_2026-12-20_follow/"; z=np.load(D+"video_measured.npz"); B=z["box"]; cap=cv2.VideoCapture(D+"001_20261219_211815/clear.ts"); M={n:YOLO("G:/DroneProject/sources/downloads/yolo/"+n) for n in("yolo11n.pt","yolo11n_turned.pt","yolo11n_turned_exact.pt")}; S={n:[] for n in M}; i=-1
for n,m in M.items(): print(n,"padding of the step-2 layers:",sorted({str(type(c).__name__)+str(getattr(c,"padding","")) for k,c in m.model.named_modules() if type(c).__name__ in("ZeroPad2d","Conv2d") and (type(c).__name__=="ZeroPad2d" or c.stride==(2,2))}))
while True:
    ok,im=cap.read(); i+=1
    if not ok: break
    b=B[i]
    if i%6 or not np.isfinite(b[0]) or b[3]>1265: continue
    for n,m in M.items():
        tr="turned" in n; s=cv2.resize(cv2.rotate(im,cv2.ROTATE_90_CLOCKWISE) if tr else im,(640,640)); r=m.predict(s,imgsz=640,conf=.1,classes=[0],verbose=False)[0].boxes.xyxy.cpu().numpy()
        if not len(r): continue
        # clockwise: new x = H - old y, new y = old x
        q=np.c_[r[:,1]*960/640,1280-r[:,2]*2,r[:,3]*960/640,1280-r[:,0]*2] if tr else r*[1.5,2,1.5,2]; c=np.abs((q[:,0]+q[:,2])/2-(b[0]+b[2])/2)+np.abs((q[:,1]+q[:,3])/2-(b[1]+b[3])/2); j=c.argmin()
        if c[j]<200: S[n].append((b[3]-b[1],(q[j,1]+q[j,3]-b[1]-b[3])/2,(q[j,0]+q[j,2]-b[0]-b[2])/2))
for n,s in S.items():
    s=np.array(s); print(n,len(s),"pictures; up/down shift (px of 1280):",{"%d-%d px tall"%(a,c):round(float(np.median(s[(s[:,0]>=a)&(s[:,0]<c),1]))) for a,c in((150,270),(270,310),(310,420),(420,900)) if ((s[:,0]>=a)&(s[:,0]<c)).any()},"across %.0f"%np.median(s[:,2]))
