import cv2,base64,json,urllib.request
from pathlib import Path
p=Path(r'G:\DroneProject\data\first-flight-review\video-review');cap=cv2.VideoCapture(r'G:\DroneProject\FirstManualFlight.MOV')
for group,times in [('opening',[0,4,8,12]),('middle',[16,20,24,28]),('ending',[32,36,40,44])]:
 blocks=[{'type':'text','text':'These are time-labeled sampled frames from a small quadcopter video. Describe observable changes across these frames. Identify uncertainty about flight, ground contact, and individual propeller movement. Avoid claiming unseen events between frames.'}]
 for t in times:
  cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,f=cap.read()
  if not ok:raise RuntimeError(t)
  f=f[1200:1900,0:650];f=cv2.resize(f,(416,448));cv2.putText(f,f'{t:.2f}s',(10,25),cv2.FONT_HERSHEY_SIMPLEX,.6,(0,255,255),2)
  _,b=cv2.imencode('.jpg',f,[cv2.IMWRITE_JPEG_QUALITY,90]);blocks.extend([{'type':'text','text':f'Frame at {t:.2f} seconds.'},{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+base64.b64encode(b).decode()}}])
 body={'model':'qwen/qwen4-35b-a3b','messages':[{'role':'user','content':blocks}],'temperature':0,'max_tokens':900,'reasoning_effort':'none','stream':False}
 req=urllib.request.Request('http://127.0.0.1:1234/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
 try:
  with urllib.request.urlopen(req,timeout=600) as r:out=json.load(r)
  (p/f'clipper-qwen35b-overview-{group}.json').write_text(json.dumps(out,indent=2),encoding='utf8')
  print(group,out['choices'][0]['message'].get('content',''),flush=True)
 except Exception as e:print(group,'ERROR',repr(e),flush=True)
