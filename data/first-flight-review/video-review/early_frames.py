import cv2
from PIL import Image,ImageDraw
from pathlib import Path
p=Path(r'G:\DroneProject\data\first-flight-review\video-review');cap=cv2.VideoCapture(r'G:\DroneProject\FirstManualFlight.MOV')
for a in [10.5,13.5,14.5,15.5,17.0,18.0,22.0,23.0,28.0,32.0]:
 images=[]
 for i in range(10):
  t=a+i*.1; cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,f=cap.read()
  if not ok:continue
  im=Image.fromarray(cv2.cvtColor(f[1250:1700,70:520],cv2.COLOR_BGR2RGB)).resize((360,360));ImageDraw.Draw(im).text((5,5),f'{t:.1f}s',fill='yellow',stroke_width=1,stroke_fill='black');images.append(im)
 sheet=Image.new('RGB',(1800,720))
 for i,im in enumerate(images):sheet.paste(im,((i%5)*360,(i//5)*360))
 sheet.save(p/f'early-{a:.1f}.jpg',quality=93)
