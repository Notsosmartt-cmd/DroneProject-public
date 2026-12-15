import cv2
from PIL import Image,ImageDraw
from pathlib import Path
p=Path(r'G:\DroneProject\data\first-flight-review\video-review')
cap=cv2.VideoCapture(r'G:\DroneProject\FirstManualFlight.MOV')
for a,b in [(15.3,16.3),(18.8,19.8),(19.8,20.8),(20.8,21.8),(33.2,34.2),(39.3,40.3),(40.3,41.3)]:
 frames=[]
 for i in range(10):
  t=a+i*.1;cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,f=cap.read()
  if not ok:continue
  crop=f[1420:1820,80:480]; im=Image.fromarray(cv2.cvtColor(crop,cv2.COLOR_BGR2RGB)); im=im.resize((400,400));ImageDraw.Draw(im).text((5,5),f'{t:.1f}s',fill='yellow',stroke_width=1,stroke_fill='black');frames.append(im)
 out=Image.new('RGB',(2000,800),'white')
 for i,im in enumerate(frames):out.paste(im,((i%5)*400,(i//5)*400))
 out.save(p/f'detail-{a:.1f}-{b:.1f}.jpg',quality=95)
