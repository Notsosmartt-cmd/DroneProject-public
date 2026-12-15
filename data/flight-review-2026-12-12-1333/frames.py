from pathlib import Path
import cv2,numpy as np,csv
p=Path(__file__).resolve().parent
src=p.parents[1]/'SecondManualFlight.MOV'
cap=cv2.VideoCapture(str(src))
pts=np.array([float(s.split(',')[0]) for s in (p/'pts.txt').read_text().splitlines() if s.strip()])
times=[[22,25,27.5,29.5,31,32,34,37,39.5,52,56,57.5,58.5,59.3,60,76,78.5,79.5,80.4,81.2,82],[112,114,115,115.5,115.8,116,116.2,116.4,116.6,116.8,117,117.15,117.25,117.30,117.35,117.4,117.45,117.5,117.6,118,122.6]]
groups=[[],[]]
used={np.argmin(abs(pts-sec)):n for n,timeset in enumerate(times) for sec in timeset}
prev=None
with open(p/'frame-motion.csv','w',newline='') as o:
 w=csv.writer(o);w.writerow(['index','pts_s','lower_scene_mean_abs_diff','changed_pixels_over_25'])
 for j,s in enumerate(pts):
  ok,a=cap.read()
  if not ok:raise ValueError(j)
  assert a.shape[:2]==(1920,1080)
  g=cv2.cvtColor(a[1150:,:],cv2.COLOR_BGR2GRAY)
  diff=cv2.absdiff(g,prev) if prev is not None else g*0
  w.writerow([j,s,round(float(diff.mean()),4),np.count_nonzero(diff>25)])
  prev=g
  if j in used:
   n=used[j];crop=a[1220:1700,40:1000] if n==0 else a[1070:1910,0:1080]
   b=cv2.resize(crop,(420,210 if not n else 327),interpolation=cv2.INTER_AREA)
   cv2.rectangle(b,(0,0),(123,25),(24,28,35),-1)
   cv2.putText(b,f'{s:.3f} s',(5,18),0,.55,(255,255,255),1,cv2.LINE_AA)
   groups[n].append(b)
for i,group in enumerate(groups):
 cv2.imwrite(str(p/('attempts.jpg' if not i else 'climb.jpg')),np.vstack([np.hstack(group[k:k+3]) for k in range(0,len(group),3)]),[cv2.IMWRITE_JPEG_QUALITY,95])
print('frames',len(pts),[len(g) for g in groups])
