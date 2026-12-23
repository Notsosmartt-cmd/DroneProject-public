# Flight 41: where the feeder pole was and how near the drone came to it. The video is fitted to the log by the drawn box (green) against the logged one;
# the pole's column is then read by eye from pictures this script writes, and its place found from the bearings along the drone's path. Local metres.
import csv,cv2,sys,numpy as np
D="G:/DroneProject/sim/flights/real/field_2026-12-20_pole/"; S=sys.argv[1]+"/fr/"; V=list(csv.DictReader(open(D+"run_20261219_213742_vision.csv"))); tv=[];bx=[]
for v in V:
    for tr in filter(None,v["tracks"].split("|")):
        f=tr.split(":")
        if f[0]==v["locked_id"] and f[5]=="1": tv.append(float(v["rx_s"])); bx.append([float(x) for x in f[1:5]])
tv=np.array(tv);bx=np.array(bx); cap=cv2.VideoCapture(D+"002_20261219_213856/detect.ts"); T=[];C=[];keep=[];t0=None
while cap.grab():
    ms=cap.get(cv2.CAP_PROP_POS_MSEC)/1000; t0=ms if t0 is None else t0; t=ms-t0
    if t>48: break
    if t<16: continue
    im=cap.retrieve()[1]; b,g,r=[im[:,:,i].astype(int) for i in range(3)]; m=(g>170)&(b<90)&(r<90); cols=np.flatnonzero(m.sum(0)>60); rows=np.flatnonzero(m.sum(1)>25)
    if len(cols)>1 and len(rows)>1: T.append(t); C.append(cols.min()+cols.max())
    if 39.8<t<43.2: keep.append((t,im.copy()))
T=np.array(T);C=np.array(C,float); o=min((np.median(np.abs(np.interp(T+x,tv,bx[:,0])-C)),x) for x in np.arange(74,84,.01)); print("video starts at Pi time %.2f (off %.1f px of 960)"%(o[1],o[0]))
np.save(S+"off41.npy",o[1]); out=[]
for t,im in keep[::3][:16]:
    im=cv2.resize(im,(480,640)); [cv2.line(im,(x,0),(x,640),(255,255,255),1) for x in range(0,480,50)]; [cv2.putText(im,str(x*2),(x+2,12),0,.35,(0,255,255),1) for x in range(0,480,50)]; cv2.putText(im,"%.2f"%(t+o[1]),(10,60),0,.9,(0,0,255),2); out.append(im)
while len(out)%8: out.append(np.zeros_like(out[0]))
cv2.imwrite(S+"pole_grid.jpg",np.vstack([np.hstack(out[i:i+8]) for i in range(0,len(out),8)]),[cv2.IMWRITE_JPEG_QUALITY,85])
