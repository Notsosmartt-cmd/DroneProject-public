import sys,json
sys.path.insert(0,r'G:\OpenClawStreamClipper\scripts\lib')
from visual_sense import motion_events
from pathlib import Path
root=Path(r'G:\DroneProject\data\first-flight-review\video-review')
for kind,name in [('original',r'G:\DroneProject\FirstManualFlight.MOV'),('cropped',str(root/'flight-crop.mp4'))]:
 events=motion_events(name,sample_fps=8,width=320,z=3,min_gap_s=.3)
 (root/f'clipper-motion-{kind}.json').write_text(json.dumps(events,indent=2),encoding='utf-8')
 print(kind, 'events', len(events), [(e['t'],e['rel']) for e in events])
