"""Ask a local LM Studio vision model about timestamped video stills.

The model receives samples, not the full video. Statements are hypotheses, not measurements.
"""
import argparse,base64,json,urllib.request,urllib.error
from pathlib import Path
from urllib.parse import urlparse
import cv2

PROMPT=('These are consecutive video frames at the labeled times of the same small quadcopter. '
        'Describe only visible changes in its body pose and visible contact with the ground. '
        'State which exact parts cannot be reliably resolved. Do not assume any part touches '
        'or a propeller stopped. Describe image-left/image-right, not aircraft-relative motor numbers.')

def main():
 p=argparse.ArgumentParser(description=__doc__.splitlines()[0])
 p.add_argument('--video',type=Path,required=True);p.add_argument('--model',required=True);p.add_argument('--out',type=Path,required=True)
 p.add_argument('--time',type=float,action='append',required=True);p.add_argument('--crop',type=int,nargs=4,metavar=('X','Y','W','H'))
 p.add_argument('--url',default='http://127.0.0.1:1234/v1/chat/completions');p.add_argument('--timeout',type=int,default=600)
 p.add_argument('--image-size',type=int,default=480);p.add_argument('--max-tokens',type=int,default=1200)
 p.add_argument('--reasoning-effort',choices=['none','minimal','low','medium','high','xhigh'])
 a=p.parse_args();host=urlparse(a.url).hostname
 if host not in ('127.0.0.1','localhost','::1'):p.error('Only a local model server is supported; source images stay on this machine')
 if a.out.exists():p.error('Output already exists; choose a new file')
 if a.image_size<64 or a.max_tokens<1:p.error('Invalid image size or token budget')
 if not a.video.is_file():p.error('Video does not exist')
 cap=cv2.VideoCapture(str(a.video));parts=[{'type':'text','text':PROMPT}]
 if not cap.isOpened():p.error('Video cannot be opened')
 for t in a.time:
  if t<0:p.error('Frame times must be nonnegative')
  cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,f=cap.read()
  if not ok:p.error(f'Cannot decode requested frame {t}')
  if a.crop:
   x,y,w,h=a.crop
   if x<0 or y<0 or w<=0 or h<=0 or x+w>f.shape[1] or y+h>f.shape[0]:p.error('Crop outside frame')
   f=f[y:y+h,x:x+w]
  scale=a.image_size/max(f.shape[:2]);f=cv2.resize(f,(round(f.shape[1]*scale),round(f.shape[0]*scale)))
  cv2.putText(f,f'{t:.2f}s',(15,35),cv2.FONT_HERSHEY_SIMPLEX,.8,(0,255,255),2)
  ok,enc=cv2.imencode('.jpg',f,[cv2.IMWRITE_JPEG_QUALITY,90])
  if not ok:raise RuntimeError('JPEG encoding failed')
  parts.extend([{'type':'text','text':f'Frame at video {t:.2f} seconds.'},{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+base64.b64encode(enc).decode()}}])
 cap.release();body={'model':a.model,'messages':[{'role':'user','content':parts}],'temperature':0,'max_tokens':a.max_tokens,'stream':False}
 if a.reasoning_effort:body['reasoning_effort']=a.reasoning_effort
 req=urllib.request.Request(a.url,data=json.dumps(body).encode(),headers={'Content-Type':'application/json'})
 try:
  with urllib.request.urlopen(req,timeout=a.timeout) as r:response=json.load(r)
 except urllib.error.HTTPError as e:
  raise SystemExit(f'Local model returned HTTP {e.code}: {e.read().decode(errors="replace")}') from e
 a.out.parent.mkdir(parents=True,exist_ok=True)
 record={'video':str(a.video.resolve()),'requested_times':a.time,'crop':a.crop,'image_size':a.image_size,'reasoning_effort':a.reasoning_effort,'model':a.model,'prompt':PROMPT,'response':response,'limits':'Requested frame timestamps are approximate; outputs are model hypotheses, not contact or RPM measurements.'}
 a.out.write_text(json.dumps(record,indent=2),encoding='utf8')
 content=response['choices'][0]['message'].get('content','')
 if not content: print('WARNING: model produced no answer; check context size and finish reason.')
 print(content)
 print(f'Saved {a.out}')
if __name__=='__main__':main()
