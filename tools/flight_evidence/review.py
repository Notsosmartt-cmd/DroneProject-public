"""Local flight video/ULog evidence timeline, adapted from OpenClawStreamClipper.

See README.md for dependencies, source attribution and interpretation limits.
"""
from __future__ import annotations
import argparse, csv, hashlib, importlib.util, json, math, shutil, subprocess, sys
from pathlib import Path

import cv2
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
from scipy.spatial.transform import Rotation
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
try:
    from pyulog import ULog
except ImportError as exc:
    raise SystemExit('pyulog missing; install tools/flight_evidence/requirements.txt') from exc

NAV = {1:'Altitude', 15:'Stabilized', 2:'Position', 14:'Offboard'}

def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return h.hexdigest()

def module_at(path):
    spec=importlib.util.spec_from_file_location('clipper_visual_sense',str(path))
    if not spec or not spec.loader: raise RuntimeError(f'Cannot load motion module: {path}')
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

def times(data, start):
    return (data['timestamp'].astype(np.int64)-int(start))/1e6

def latest(data, start, t):
    ts=times(data,start)
    if not len(ts) or t < ts[0] or t > ts[-1]: return None
    i=np.searchsorted(ts,t,side='right')-1
    return {k:v[i] for k,v in data.items()}

def transitions(name, ts, values, label):
    result=[]
    for i in np.r_[0,np.flatnonzero(values[1:] != values[:-1])+1]:
        if ts[i] < 0: continue
        val=int(values[i]); result.append({'log_s':round(float(ts[i]),3),'kind':name,'value':label(val)})
    return result

def media_probe(path):
    ffprobe=shutil.which('ffprobe')
    if not ffprobe: raise SystemExit('ffprobe is required on PATH')
    p=subprocess.run([ffprobe,'-v','error','-show_entries','format=duration:stream=codec_type,width,height,r_frame_rate','-of','json',str(path)],capture_output=True,text=True,check=True)
    return json.loads(p.stdout)

def extract_audio(video,out):
    ffmpeg=shutil.which('ffmpeg')
    if not ffmpeg: return None,'ffmpeg missing'
    p=subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-y','-i',str(video),'-map','0:a:0','-ac','1','-ar','16000',str(out)],capture_output=True,text=True)
    if p.returncode: return None,p.stderr.strip() or 'No readable audio'
    sr, y=wavfile.read(out); y=y.astype(np.float64)/32768.; n=800
    if len(y)<n: return None,'Audio too short'
    y=sosfilt(butter(3,[500,2000],btype='bandpass',fs=sr,output='sos'),y)
    return (np.arange(len(y)//n)*n/sr, np.sqrt(np.mean(y[:len(y)//n*n].reshape(-1,n)**2,axis=1))),None

def corner_heights(q):
    # PX4 attitude is body-FRD to world-NED. Relative rotor centers only.
    if not np.all(np.isfinite(q)) or np.linalg.norm(q)<1e-9:return None
    xyz=np.array([[1,1,0],[-1,-1,0],[1,-1,0],[-1,1,0]],float)
    return Rotation.from_quat([q[1],q[2],q[3],q[0]]).apply(xyz)[:,2]

def frame_sheets(video, event_times, folder, crop):
    folder.mkdir(exist_ok=True)
    cap=cv2.VideoCapture(str(video)); result=[]
    if not cap.isOpened(): raise RuntimeError('Cannot decode video')
    for k, t in enumerate(event_times):
        tiles=[]
        for delta in (-.4,-.2,0,.2,.4):
            target=max(0.,t+delta); cap.set(cv2.CAP_PROP_POS_MSEC,target*1000); ok,f=cap.read()
            if not ok: continue
            if crop:
                x,y,w,h=crop
                if x<0 or y<0 or w<=0 or h<=0 or x+w>f.shape[1] or y+h>f.shape[0]:
                    raise ValueError(f'Crop {crop} outside frame {f.shape[1]}x{f.shape[0]}')
                f=f[y:y+h,x:x+w]
            scale=min(480/f.shape[1],360/f.shape[0]); f=cv2.resize(f,(max(1,int(f.shape[1]*scale)),max(1,int(f.shape[0]*scale))))
            canvas=np.zeros((390,480,3),dtype=np.uint8);canvas[30:30+f.shape[0],:f.shape[1]]=f
            cv2.putText(canvas,f'requested {target:.2f}s',(8,21),cv2.FONT_HERSHEY_SIMPLEX,.55,(0,255,255),1,cv2.LINE_AA);tiles.append(canvas)
        if tiles:
            path=folder/f'event_{k+1:03d}_{t:.2f}s.jpg';cv2.imwrite(str(path),np.hstack(tiles));result.append({'video_s':t,'sheet':str(path.relative_to(folder.parent))})
    cap.release();return result

def main():
    ap=argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--video',type=Path,required=True);ap.add_argument('--ulog',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--clipper-root',type=Path,default=Path('G:/OpenClawStreamClipper'))
    ap.add_argument('--offset',type=float,help='Provisional video seconds = log-relative seconds + offset; omit to avoid alignment')
    ap.add_argument('--offset-uncertainty',type=float,default=.3,help='User-supplied timing sensitivity in seconds (not statistical confidence)')
    ap.add_argument('--crop',type=int,nargs=4,metavar=('X','Y','W','H'))
    ap.add_argument('--qav250-corners',action='store_true',help='Enable the documented QAV250 motor mapping and ideal geometry assumption')
    ap.add_argument('--event',type=float,action='append',default=[],help='Additional video event time for frame sheet; repeatable')
    ap.add_argument('--max-motion',type=int,default=12); ap.add_argument('--motion-fps',type=float,default=8.)
    a=ap.parse_args()
    for p in (a.video,a.ulog):
        if not p.is_file(): ap.error(f'Input not found: {p}')
    if a.out.exists() and any(a.out.iterdir()):ap.error('Output directory must be empty to preserve previous results')
    if a.offset_uncertainty<0 or a.max_motion<0 or a.motion_fps<=0:ap.error('Invalid timing or motion setting')
    a.out.mkdir(parents=True,exist_ok=True)
    module=a.clipper_root/'scripts/lib/visual_sense.py'
    if not module.is_file():ap.error(f'Clipper motion module not found: {module}; set --clipper-root')
    metadata=media_probe(a.video);motion=module_at(module).motion_events(str(a.video),sample_fps=a.motion_fps,width=320,z=3,min_gap_s=.3)
    u=ULog(str(a.ulog)); data={x.name:x.data for x in u.data_list if x.multi_id==0}; start=u.start_timestamp
    logevents=[]
    if 'actuator_armed' in data:
        z=data['actuator_armed'];ts=times(z,start)
        for key in ('armed','kill'):
            if key in z:logevents+=transitions(key,ts,z[key],lambda v:v)
    if 'vehicle_status' in data:
        z=data['vehicle_status'];logevents+=transitions('mode',times(z,start),z['nav_state'],lambda v:NAV.get(v,str(v)))
    logevents.sort(key=lambda e:e['log_s'])
    audio,audio_error=extract_audio(a.video,a.out/'audio.wav')
    chosen=sorted(set(round(float(x),3) for x in (a.event+[e['t'] for e in sorted(motion,key=lambda e:e['energy'],reverse=True)[:a.max_motion]])))
    sheets=frame_sheets(a.video,chosen,a.out/'frames',a.crop)
    events=[]
    for m in motion:events.append({'video_s':m['t'],'log_s':None,'kind':'motion','value':m['rel'],'note':'frame-change proposal; not impact detection'})
    for e in logevents:
        events.append({'video_s':round(e['log_s']+a.offset,3) if a.offset is not None else None,'log_s':e['log_s'],'kind':e['kind'],'value':e['value'],'note':'mapped using supplied provisional offset' if a.offset is not None else 'no video alignment supplied'})
    events.sort(key=lambda x:(x['video_s'] is None,x['video_s'] if x['video_s'] is not None else x['log_s']))
    with open(a.out/'events.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['video_s','log_s','kind','value','note']);w.writeheader();w.writerows(events)
    comparisons=[]
    if a.offset is not None:
        for v in chosen:
            row={'video_s':v,'nominal_log_s':round(v-a.offset,3),'offset_s':a.offset,'offset_sensitivity_s':a.offset_uncertainty}
            for topic in ('actuator_motors','vehicle_attitude','rate_ctrl_status','vehicle_land_detected','actuator_armed'):
                if topic not in data:continue
                z=latest(data[topic],start,v-a.offset)
                if z is None:continue
                if topic=='actuator_motors':row['motor_command']=[float(z[f'control[{i}]']) if np.isfinite(z[f'control[{i}]']) else None for i in range(4)]
                if topic=='vehicle_attitude':
                    q=np.array([z[f'q[{i}]'] for i in range(4)]); h=corner_heights(q)
                    if h is not None:
                        e=Rotation.from_quat([q[1],q[2],q[3],q[0]]).as_euler('xyz',degrees=True);row['roll_pitch_deg']=[round(float(e[0]),2),round(float(e[1]),2)]
                        if a.qav250_corners:row['ideal_lowest_center']='M'+str(int(np.argmax(h))+1)
                if topic=='rate_ctrl_status':row['rate_integral']=[float(z[k]) for k in ('rollspeed_integ','pitchspeed_integ','yawspeed_integ')]
                if topic=='vehicle_land_detected':row['landed']={k:bool(z[k]) for k in ('landed','maybe_landed','ground_contact')}
                if topic=='actuator_armed':
                    if 'armed' in z:row['armed']=bool(z['armed'])
                    if 'kill' in z:row['kill']=bool(z['kill'])
            # Model-derived corner ranking sensitivity to supplied alignment uncertainty.
            if a.qav250_corners and 'vehicle_attitude' in data:
                counts={f'M{i}':0 for i in range(1,5)}
                for off in np.linspace(a.offset-a.offset_uncertainty,a.offset+a.offset_uncertainty,9):
                    z=latest(data['vehicle_attitude'],start,v-off)
                    if z is not None:
                        h=corner_heights(np.array([z[f'q[{i}]'] for i in range(4)]))
                        if h is not None:counts[f'M{int(np.argmax(h))+1}']+=1
                row['ideal_lowest_center_sensitivity']=counts
            comparisons.append(row)
    fig,axs=plt.subplots(3,1,figsize=(15,8),sharex=a.offset is not None)
    if audio is not None:axs[0].plot(*audio,lw=.8);axs[0].set_ylabel('Audio 500–2000 Hz RMS');axs[0].set_xlabel('video s')
    else:axs[0].text(.1,.5,'Audio unavailable: '+str(audio_error),transform=axs[0].transAxes)
    if motion:axs[1].scatter([e['t'] for e in motion],[e['energy'] for e in motion],s=12);axs[1].set_ylabel('Frame change');axs[1].set_xlabel('video s')
    if 'actuator_motors' in data:
        z=data['actuator_motors']; t=times(z,start);mask=(t>=0)&(t<=(u.last_timestamp-start)/1e6)
        if 'actuator_armed' in data:
            ar=data['actuator_armed'];ix=np.clip(np.searchsorted(times(ar,start),t,side='right')-1,0,len(ar['timestamp'])-1)
            if 'armed' in ar:mask &= ar['armed'][ix].astype(bool)
            if 'kill' in ar:mask &= ~ar['kill'][ix].astype(bool)
        for i in range(4):axs[2].plot(t[mask]+(a.offset or 0),z[f'control[{i}]'][mask],lw=.7,label=f'M{i+1}')
        axs[2].legend(ncol=4);axs[2].set_ylabel('Motor command');axs[2].set_xlabel('video s (supplied offset)' if a.offset is not None else 'log-relative s (NOT aligned)')
    for ax in axs:ax.grid(alpha=.25)
    fig.tight_layout();fig.savefig(a.out/'timeline.png',dpi=130);plt.close(fig)
    meta={'video':str(a.video.resolve()),'video_sha256':sha(a.video),'ulog':str(a.ulog.resolve()),'ulog_sha256':sha(a.ulog),'video_metadata':metadata,'log_start_boot_us':int(start),'log_duration_s':(u.last_timestamp-start)/1e6,'video_minus_log_offset_s':a.offset,'offset_sensitivity_s':a.offset_uncertainty if a.offset is not None else None,'audio_error':audio_error,'clipper_motion_module':str(module),'qav250_corner_model_enabled':a.qav250_corners,'motion_events':motion,'log_events':logevents,'event_sheets':sheets,'comparisons':comparisons,'limits':['Motion and sound peaks are proposals, not proof of impact.','Motor commands and PWM outputs are not measured RPM or thrust.','Corner heights assume ideal equal-arm geometry, correct attitude/mapping and level ground; they do not prove blade contact.','Alignment offset is supplied, not automatically verified; sensitivity samples are not probabilities.','Requested frame times may differ from decoded timestamps.']}
    (a.out/'review.json').write_text(json.dumps(meta,indent=2,allow_nan=False,default=str),encoding='utf8')
    print(f'Wrote {a.out}: {len(motion)} motion events, {len(logevents)} log events, {len(sheets)} frame sheets. Offset: {a.offset}')

if __name__=='__main__':main()
