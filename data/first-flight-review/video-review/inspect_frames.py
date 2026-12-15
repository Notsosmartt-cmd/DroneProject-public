import cv2, numpy as np, math
from pathlib import Path
from PIL import Image,ImageDraw
p=Path(r'G:\DroneProject\data\first-flight-review\video-review')
cap=cv2.VideoCapture(r'G:\DroneProject\FirstManualFlight.MOV')
print('size',cap.get(cv2.CAP_PROP_FRAME_WIDTH),cap.get(cv2.CAP_PROP_FRAME_HEIGHT),'fps',cap.get(cv2.CAP_PROP_FPS),'frames',cap.get(cv2.CAP_PROP_FRAME_COUNT))
fps=cap.get(cv2.CAP_PROP_FPS); n=int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); samples=[]; prev=None; motion=[]
for i in range(n):
 ok,frame=cap.read()
 if not ok: break
 t=i/fps
 # whole lower half; retain native resolution, no claim of physical contact
 roi=frame[1200:1900,0:650]
 g=cv2.cvtColor(roi,cv2.COLOR_BGR2GRAY)
 if prev is not None: motion.append((t,float(np.mean(cv2.absdiff(g,prev)))))
 prev=g
 if i%30==0:
  small=cv2.resize(roi,(390,420)); img=Image.fromarray(cv2.cvtColor(small,cv2.COLOR_BGR2RGB)); ImageDraw.Draw(img).text((5,5),f'{t:.2f}s',fill='yellow',stroke_width=1,stroke_fill='black'); samples.append(img)
for i in range(0,len(samples),12):
 sheet=Image.new('RGB',(390*4,420*3),'white')
 for j,im in enumerate(samples[i:i+12]):sheet.paste(im,((j%4)*390,(j//4)*420))
 sheet.save(p/f'overview_{i//2:02d}-{min((i+11)//2,47):02d}.jpg',quality=92)
np.savetxt(p/'frame-motion.csv',motion,delimiter=',',header='video_seconds,mean_absolute_pixel_difference',comments='')
