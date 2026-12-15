from pathlib import Path
import cv2,base64,json,urllib.request,time
p=Path(r'G:\DroneProject\data\first-flight-review\video-review')
cap=cv2.VideoCapture(r'G:\DroneProject\FirstManualFlight.MOV')
def query(window,times):
 blocks=[{'type':'text','text':'These are consecutive video frames at the labeled times of the same small quadcopter. Describe only visible changes in its body pose and visible contact with carpet. State which exact parts cannot be reliably resolved. Do not assume any part touches or a propeller stopped. Describe image-left/image-right, not aircraft-relative motor numbers.'}]
 for t in times:
  cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,f=cap.read()
  if not ok: raise ValueError(t)
  f=f[1350:1800,60:510];f=cv2.resize(f,(480,480),interpolation=cv2.INTER_CUBIC)
  cv2.putText(f,f'{t:.2f}s',(15,35),cv2.FONT_HERSHEY_SIMPLEX,.8,(0,255,255),2)
  ok,enc=cv2.imencode('.jpg',f,[cv2.IMWRITE_JPEG_QUALITY,90]);blocks.extend([{'type':'text','text':f'Frame at video {t:.2f} seconds.'},{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+base64.b64encode(enc).decode()}}])
 body={'model':'qwen/qwen4-35b-a3b','messages':[{'role':'user','content':blocks}],'temperature':0,'max_tokens':1200, 'reasoning_effort':'none','stream':False}
 request=urllib.request.Request('http://127.0.0.1:1234/v1/chat/completions',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
 try:
  with urllib.request.urlopen(request,timeout=600) as r: result=json.load(r)
 except Exception as e:
  print(window,'ERROR',repr(e),getattr(e,'read',lambda:b'')().decode(errors='replace'));return
 (p/f'clipper-qwen35b-vlm-{window}.json').write_text(json.dumps(result,indent=2),encoding='utf8'); print(window,json.dumps(result['choices'][0]['message'],ensure_ascii=False))
query('33s',[33.2,33.5,33.7,33.9,34.1])
query('40s',[39.9,40.1,40.3,40.5,40.8])

