from info import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
import csv,hashlib,subprocess,json
notes=[
'Moves toward the sofa and tips. Rapid yaw and a large attitude excursion near the carpet.',
'Crosses the carpet to camera right. Little sustained height evidence.',
'Short floor-level turn with a large roll excursion.',
'Mostly stationary, then tilts. The takeoff flag alone overstates flight.',
'Rapid rotation near the carpet, with very little height change.',
'The scene changes to tile. Clear climb past the stairs toward the hall. Upward speed still positive near kill. The largest shock follows by 1.24 s.',
'Moves rapidly down the hall at low height. A dog crosses the path. Kill briefly released again.',
'Tips and spins near the wall. Peak yaw near -403 degrees/s.',
'Extended rotation while tilted on tile. At 118.2 s yaw was about -336 degrees/s against a positive request. Floor contact confounds motor diagnosis.',
'Climbs past the stairs. Stick falls from 73% to 36% and estimated climb reverses before kill.',
'Clear lift. Stick reaches bottom before kill. Kill releases after 73 ms and toggles again later.',
'Climbs toward the stairs. Still requesting climb just before kill.',
'Strongest logged rise in this set. Visible climb toward stairs, then out of view. Kill precedes largest shock by 1.08 s.',
'Crosses the room low. Emergency estimate during powered flight. Kill precedes strongest shock.',
'Clear climb past sofa. Kill precedes large roll and impact. Attitude failure message follows.',
'Turns near floor then darts left. Large throttle increase just before kill.',
'Climbs above sofa and exits top of image. Vertical speed conflicts with the visible climb. Kill releases after 74 ms. Large roll and shocks occur before final kill.']
head="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Manual flight review · 14 December</title><style>body{font:17px/1.55 system-ui;color:#182a42;background:#f4f7fa;max-width:1100px;margin:3% auto;padding:2%}article,section{background:white;padding:2% 4%;margin:18px 0;border-radius:14px}img{width:100%}a,h2{color:#006b69}small{color:#556579}h1{line-height:1.15}a{margin-right:10px}</style>"""
page=head+"""<small>14 DEC 2026 · PIXHAWK / PX4 · 17 ULOGS</small><h1>Three Altitude sessions</h1><section><b>Lift is demonstrated. Reliable height control remains unproven.</b> Fourth ends with a visible climb. Fifth includes both ground spins and strong climbs. Sixth shows a sustained rise despite requests for level flight or descent. No valid horizontal position or sampled vehicle failsafe in any run. Motor outputs are requests. No RPM evidence identifies a weak motor.<p>Review <a href=#l26>26 · spin</a><a href=#l30>30 · climb</a><a href=#l34>34 · height and kill</a><a href=manifest.tsv>Original names and SHA-256</a></section>"""
for n,ids,off in [('Fourth',range(18,24),-99.75),('Fifth',range(24,31),-27.9),('Sixth',range(31,35),-53.65)]:
 video=Path('../../'+n+'ManualFlight.MOV')
 meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration:format_tags=creation_time,com.apple.quicktime.creationdate','-of','json',str(video)]))['format']
 meta.update(sha256=hashlib.sha256(video.read_bytes()).hexdigest(),path=str(video.resolve()),offset=off)
 Path(n+'/source.json').write_text(json.dumps(meta,indent=2))
 page+=f'<h2>{n} · {meta["tags"]["com.apple.quicktime.creationdate"][11:19]} EST</h2><a href="{video.as_posix()}">Source MOV</a><a href="{n}/audio.wav">Audio</a><a href="{n}/events.csv">Events</a><img src="{n}/overview.jpg">'
 db=np.load(n+'/audio.npy')
 with open(n+'/events.csv','w',newline='') as file:
  w=csv.writer(file);w.writerow('log start_s first_kill_s peak_accel_s peak_accel_mss prekill_min_V prekill_max_throttle_pct prekill_max_relative_z_up_m prekill_min_yaw_dps prekill_max_yaw_dps switch_events notes'.split())
  for i in ids:
   _,b,u=load(i);t0=u.start_timestamp/1e6+off;t=b.t+t0;k=t[b.kill>0][0];a=b[t<k];shock=t[b.acc.argmax()]
   d=u.get_dataset('manual_control_switches').data;v=d['kill_switch'];sw=[(d['timestamp'][j]/1e6+off,'ON' if v[j]==1 else 'OFF') for j in np.where(np.diff(v)!=0)[0]+1]
   st=' / '.join(f'{x:.3f} {y}' for x,y in sw)
   w.writerow([i,*[round(x,3) for x in [t0,k,shock,max(b.acc),min(a.V),max(a.thr),max(a.h),min(a.gyro),max(a.gyro)]],st,notes[i-18]])
   fig,ax=plt.subplots(6,1,sharex=True,figsize=(12,9),layout='constrained')
   def add(j,label,*pairs):
    for key,x in pairs:ax[j].plot(t,x,label=key,lw=1.35)
    ax[j].set_ylabel(label);ax[j].grid(alpha=.2);ax[j].legend(loc='upper left',fontsize=8,ncol=5)
    for x,y in sw:ax[j].axvline(x,color='crimson' if y=='ON' else 'teal',ls='--',lw=1)
   add(0,'percent',('stick',b.thr),('thrust request',-100*b.tz))
   add(1,'m/s up',('requested',-b.vzsp),('estimated',b.up))
   d=u.get_dataset('vehicle_air_data').data;bar=np.interp(t,d['timestamp']/1e6+off,d['baro_alt_meter'])
   add(2,'metres',('local height change',b.h),('barometer change',bar-bar[0]),('velocity integral',np.cumsum(b.up)*.02))
   add(3,'degrees',('pitch',b.p),('pitch target',b.ps),('roll',b.r))
   add(4,'deg/s',('yaw rate',b.gyro),('target',b.ys))
   add(5,'pack V',('voltage',b.V));a2=ax[5].twinx();a2.plot(np.arange(len(db))/20,db,c='grey',alpha=.5);a2.set_ylabel('audio · relative dB')
   ax[5].set(xlim=(t0,min(t[-1],max(k+2,sw[-1][0]+.6))),xlabel='Video seconds    |    dashed red = kill on, green = released')
   fig.savefig(f'{n}/{i}.png',dpi=110);plt.close(fig)
   page+=f'<article id=l{i}><h2>Log {i} · {t0:.2f}–{k:.2f} s to first kill</h2>{notes[i-18]}<p>Kill transitions in video seconds · {st}<br>Largest sampled acceleration magnitude {max(b.acc):.1f} m/s² at {shock:.2f} s. Minimum voltage before first kill {min(a.V):.2f} V.</p><a href="{n}/log_{i}.ulg">ULog</a><a href="{n}/{i}.csv">Telemetry</a><a href="{video.as_posix()}#t={t0:.2f}">Video</a><img loading=lazy src="{n}/{i}.png"></article>'
page+='''<section><h2>Reading the evidence</h2>Video seconds equal PX4 boot seconds plus offsets −99.75, −27.90 and −53.65. Cross-correlation of mean motor commands and 660–2580 Hz audio power at 50 ms intervals. Allow several tenths for video alignment. Switch durations use the onboard clock. Charts use previous samples on a 20 ms grid, with endpoints extended where data are missing. Interpret requests only during active control. Acceleration includes gravity. Local height and its velocity integral can disagree during estimator corrections. Neither measures floor clearance. See the accompanying report for caveats.</section>'''
Path('report.html').write_text(page,encoding='utf8')
