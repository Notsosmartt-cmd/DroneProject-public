# Every picture of the clean flight video measured again on the PC at full size: the person's box (YOLO11n, 1280) and joints (YOLO11n-pose, 1280). Writes video_measured.npz (private, beside the video).
import cv2,numpy as np,subprocess,sys
from ultralytics import YOLO
D="G:/DroneProject/sim/flights/real/field_2026-12-20_follow/"; f=D+"001_20261219_211815/clear.ts"
if len(sys.argv)>2: D,f=sys.argv[1],sys.argv[1]+sys.argv[2]   # folder/ video: writes video_measured.npz there (or OUT name with a third argument)
OUT=sys.argv[3] if len(sys.argv)>3 else "video_measured.npz"
pts=[float(x.strip().strip(",")) for x in subprocess.run(["ffprobe","-v","error","-select_streams","v","-show_entries","packet=pts_time","-of","csv=p=0",f],capture_output=True,text=True).stdout.split() if x.strip().strip(",")]
a=YOLO("sources/downloads/yolo/yolo11n.pt"); b=YOLO("sources/downloads/yolo_pose/yolo11n-pose.pt"); c=cv2.VideoCapture(f); B=[];K=[]
while True:
    ok,im=c.read()
    if not ok:break
    r=a.predict(im,imgsz=1280,conf=.25,classes=[0],verbose=False)[0].boxes; B.append(max(r.xyxy.cpu().numpy().tolist(),key=lambda v:(v[2]-v[0])*(v[3]-v[1]),default=[np.nan]*4))
    p=b.predict(im,imgsz=1280,conf=.25,verbose=False)[0]; i=int(np.argmax(p.boxes.conf.cpu().numpy())) if len(p.boxes) else -1; K.append(p.keypoints.data[i].cpu().numpy() if i>=0 else np.full((17,3),np.nan))
np.savez(D+OUT,pts=np.array(sorted(pts)),box=np.array(B),kp=np.array(K)); print(len(B),"pictures",len(pts),"times; person in",np.isfinite(np.array(B)[:,0]).sum())
