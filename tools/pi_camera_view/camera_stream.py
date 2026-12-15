#!/usr/bin/env python3
"""Live view of the Pi's camera in a browser on the PC (runs on the Pi, standard library only).

    python3 camera_stream.py [--detect] [--roll ccw] [--width 1280 --height 960 --fps 15 --quality 80 --port 8080]

Open http://192.168.50.2:8080/ on the PC. The page shows the camera turned upright by the browser (the Pi does no
turning: the camera is rolled 90 degrees to the left, wiki/references/drone-camera-mount-as-built.md, so --roll ccw
is the default; --roll 0 shows the raw sensor picture). Other pages: /stream.mjpg (the raw stream), /snapshot.jpg
(one frame), /status (the camera tool's last messages).

Focus: the page shows a sharpness number for the yellow box in the middle of the picture (variance of the Laplacian
of the box's brightness, a relative number: compare readings of the same scene only), the best value so far and a
10-second graph. The lens has no motor, so the focus is turned by hand: see wiki/references/drone-camera-mount-as-built.md
("Focusing") and the chart tools/pi_camera_view/focus_chart_A4_landscape.png.

Record and Photo buttons: files are saved on the Pi in ~/camera_captures/ (--out-dir), named with the PC's clock:
<YYYYMMDD_HHMMSS>_rec.avi (the stream's JPEG frames copied into an AVI, plus a _rec.json with the settings and the frame
count) and <YYYYMMDD_HHMMSS>_photo.jpg (the stream's current frame, same size as the stream). They are saved in the
sensor's own orientation, NOT turned (the page turns the picture only for display); turn 90 degrees anticlockwise to
make them upright. A recording keeps the camera open even if the page is closed, stops at --max-record-s (600) or when
the Pi has under 0.5 GB free. The page's "saved files" link lists them with download links; from the PC,
`bash tools/pi_camera_view/fetch_captures.sh` copies them to sources/downloads/camera_captures/ and makes upright copies.

--detect loads Raspberry Pi's stock detector (SSD MobileNet) onto the sensor and draws its boxes on the picture
(about 8 s to load). It sees the sensor's picture, i.e. sideways on this mount.

The camera is opened only while a browser is watching, and one process can hold it at a time: stop the stream
(Ctrl+C, or close the page for 3 s) before starting the node, a recording or any other camera test.
It listens on the cable to the PC only (192.168.50.2); --bind changes that.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import threading
import time
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

SSD = "/usr/share/rpi-camera-assets/imx500_mobilenet_ssd.json"

PAGE = """<!doctype html><meta charset=utf-8><title>Pi camera</title>
<body style="margin:0;background:#111;color:#ddd;font:14px sans-serif">
<div style="padding:6px 10px">Pi camera, shown <b id=rl></b> &middot; <span id=msg>connecting...</span>
 &middot; <a href="/snapshot.jpg" style="color:#8cf">snapshot</a> &middot; view:
 <a href="?roll=0" style="color:#8cf">raw</a> <a href="?roll=ccw" style="color:#8cf">upright (ccw)</a>
 <a href="?roll=cw" style="color:#8cf">cw</a> <a href="?roll=180" style="color:#8cf">180</a></div>
<div style="padding:4px 10px 4px;font-size:15px">
 <button id=recb style="font-size:16px;padding:4px 14px">&#9679; Record</button>
 <button id=phb style="font-size:16px;padding:4px 14px">Photo</button>
 <span id=recmsg style="color:#fc8"></span> <a href="/files" target=_blank style="color:#8cf">saved files</a>
 <span style="color:#999">(kept on the Pi, in the sensor's own orientation, not turned)</span></div>
<div style="padding:2px 10px 8px;font-size:15px">
 <b>Focus meter</b> (yellow box, the centre of the picture): sharpness <b id=sh style="font-size:22px">-</b>
 &middot; best so far <b id=pk>-</b> <span id=pct></span>
 &middot; <button id=rst>reset best</button> <button id=big>box bigger</button> <button id=sml>box smaller</button>
 <br><canvas id=spark width=420 height=44 style="background:#222;margin-top:4px"></canvas>
 <span id=hint style="color:#999"> higher is sharper; turn the lens a little, wait a second, read it; go past the best and come back</span></div>
<div style="display:flex;flex-wrap:wrap;gap:12px;padding:0 10px 10px;align-items:flex-start">
 <div id=wrap style="position:relative;overflow:hidden"><div id=stage style="position:absolute;left:0;top:0;transform-origin:0 0">
  <img id=im style="display:block"><div id=roi style="position:absolute;border:2px solid #ff0;box-sizing:border-box;pointer-events:none"></div></div></div>
 <div><div style="color:#999;padding-bottom:3px">the yellow box, enlarged</div>
  <div id=zbox style="position:relative;overflow:hidden"><canvas id=zc style="position:absolute;left:0;top:0;transform-origin:0 0;image-rendering:pixelated"></canvas></div></div>
</div>
<canvas id=cv style="display:none"></canvas>
<script>
const roll=new URLSearchParams(location.search).get('roll')||'%ROLL%';
const $=id=>document.getElementById(id), im=$('im'), wrap=$('wrap'), stage=$('stage'), roi=$('roi'), msg=$('msg');
const zc=$('zc'), zbox=$('zbox'), cv=$('cv'), ctx=cv.getContext('2d',{willReadFrequently:true}), zx=zc.getContext('2d');
const spark=$('spark'), sx=spark.getContext('2d');
$('rl').textContent = roll=='0' ? 'as the sensor sees it' : 'turned '+roll;
let frac=0.08, best=0, hist=[], smooth=[];   // the box is 8% of the picture width: 23 cm across at 2.5 m
function turn(el,w,h,s){            // show an element of natural size w x h turned like the picture, scaled by s
  const q=(roll=='ccw'||roll=='cw'); let t='scale('+s+')';
  if(roll=='ccw') t='translate(0px,'+(w*s)+'px) rotate(-90deg) scale('+s+')';
  if(roll=='cw') t='translate('+(h*s)+'px,0px) rotate(90deg) scale('+s+')';
  if(roll=='180') t='translate('+(w*s)+'px,'+(h*s)+'px) rotate(180deg) scale('+s+')';
  el.style.transform=t; return q?[h*s,w*s]:[w*s,h*s];
}
function roiRect(){const W=im.naturalWidth,H=im.naturalHeight,rw=Math.max(32,Math.round(W*frac/2)*2),rh=Math.round(rw*3/4/2)*2;
  return {x:Math.round((W-rw)/2),y:Math.round((H-rh)/2),w:rw,h:rh};}
function fit(){
  const W=im.naturalWidth,H=im.naturalHeight; if(!W) return;
  const q=(roll=='ccw'||roll=='cw'), vw=q?H:W, vh=q?W:H, s=Math.min((innerWidth-30)*(innerWidth>900?0.6:1)/vw,(innerHeight-150)/vh);
  stage.style.width=W+'px'; stage.style.height=H+'px'; im.width=W; im.height=H;
  const b=turn(stage,W,H,s); wrap.style.width=b[0]+'px'; wrap.style.height=b[1]+'px';
  const r=roiRect(); roi.style.left=r.x+'px'; roi.style.top=r.y+'px'; roi.style.width=r.w+'px'; roi.style.height=r.h+'px';
  roi.style.borderWidth=Math.max(2,2/s)+'px';
  zc.width=r.w; zc.height=r.h; const zs=Math.max(1,Math.min(5,Math.floor(360/Math.max(r.w,r.h)*(q?1:1))));
  const zb=turn(zc,r.w,r.h,zs); zbox.style.width=zb[0]+'px'; zbox.style.height=zb[1]+'px';
  msg.textContent=W+' x '+H+' from the sensor, box '+r.w+' x '+r.h+' px';
}
function measure(){
  const W=im.naturalWidth; if(!W) return; const r=roiRect();
  cv.width=r.w; cv.height=r.h; ctx.drawImage(im,r.x,r.y,r.w,r.h,0,0,r.w,r.h);
  const img=ctx.getImageData(0,0,r.w,r.h), d=img.data, n=r.w*r.h, g=new Float32Array(n);
  for(let i=0;i<n;i++) g[i]=0.299*d[4*i]+0.587*d[4*i+1]+0.114*d[4*i+2];
  let s1=0,s2=0,c=0; for(let y=1;y<r.h-1;y++) for(let x=1;x<r.w-1;x++){const i=y*r.w+x,l=4*g[i]-g[i-1]-g[i+1]-g[i-r.w]-g[i+r.w]; s1+=l; s2+=l*l; c++;}
  const v=s2/c-(s1/c)*(s1/c);
  zx.putImageData(img,0,0);
  smooth.push(v); if(smooth.length>3) smooth.shift();
  const sm=smooth.reduce((a,b)=>a+b,0)/smooth.length;
  hist.push(sm); if(hist.length>140) hist.shift(); if(sm>best) best=sm;
  $('sh').textContent=sm.toFixed(0); $('pk').textContent=best.toFixed(0); $('pct').textContent='('+Math.round(100*sm/Math.max(best,1))+'% of best)';
  sx.clearRect(0,0,spark.width,spark.height); const mx=Math.max(best,1);
  sx.strokeStyle='#4f4'; sx.beginPath(); hist.forEach((h,i)=>{const X=i*spark.width/140,Y=spark.height-2-(spark.height-4)*h/mx; i?sx.lineTo(X,Y):sx.moveTo(X,Y);}); sx.stroke();
}
$('rst').onclick=()=>{best=0;hist=[];smooth=[];};
$('big').onclick=()=>{frac=Math.min(0.5,frac*1.4);best=0;hist=[];fit();};
$('sml').onclick=()=>{frac=Math.max(0.04,frac/1.4);best=0;hist=[];fit();};
const pad=n=>String(n).padStart(2,'0');
function stamp(){const d=new Date(); return d.getFullYear()+pad(d.getMonth()+1)+pad(d.getDate())+'_'+pad(d.getHours())+pad(d.getMinutes())+pad(d.getSeconds());}
async function api(path,post){const r=await fetch(path+(path.includes('?')?'&':'?')+'name='+stamp(),{method:post?'POST':'GET'}); return r.json();}
let recording=false, photoNote='', photoUntil=0;
async function poll(){
  try{
    const s=await api('/rec/status'); recording=s.recording; const b=$('recb');
    b.innerHTML = s.recording ? '&#9632; Stop recording' : '&#9679; Record'; b.style.background = s.recording ? '#c22' : ''; b.style.color = s.recording ? '#fff' : '';
    let t='';
    if(s.recording) t='recording '+s.elapsed.toFixed(0)+' s, '+s.frames+' frames, '+(s.bytes/1e6).toFixed(1)+' MB (stops itself after '+s.max_s+' s)';
    else if(s.busy) t='finishing the last recording...';
    else if(s.last) t = s.last.error ? 'last recording FAILED: '+s.last.error : 'saved '+s.last.file+' ('+s.last.frames+' frames, '+s.last.seconds+' s, '+(s.last.bytes/1e6).toFixed(1)+' MB) in '+s.dir+' on the Pi';
    if(photoNote && Date.now()<photoUntil) t += (t?' | ':'')+photoNote;
    $('recmsg').textContent=t;
  }catch(e){}
}
$('recb').onclick=async()=>{const r=await api(recording?'/rec/stop':'/rec/start',true); if(!r.ok){$('recmsg').textContent=r.message;} poll();};
$('phb').onclick=async()=>{const r=await api('/photo',true); photoNote = r.ok ? 'photo saved: '+r.message+' in '+r.dir+' on the Pi' : 'photo failed: '+r.message; photoUntil=Date.now()+10000; poll();};
setInterval(poll,1000); poll();
im.onload=fit; addEventListener('resize',fit); setInterval(fit,1500); setInterval(measure,200);
im.onerror=()=>fetch('/status').then(r=>r.text()).then(t=>msg.textContent='no picture: '+t);
im.src='/stream.mjpg?'+Date.now();
</script>"""


def clean_name(name):
    """The PC's time stamp sent by the page (YYYYMMDD_HHMMSS); the Pi's own clock if it is missing or odd."""
    if name and re.fullmatch(r"[0-9]{8}_[0-9]{6}", name):
        return name
    return datetime.now().strftime("%Y%m%d_%H%M%S")


class Recorder:
    """The stream's JPEG frames written one after another to <name>_rec.mjpeg (see Camera._finish for the .avi)."""

    def __init__(self, directory, name, info):
        self.dir, self.name, self.info = Path(directory), name, info
        self.raw = self.dir / f"{name}_rec.mjpeg"
        self.f = open(self.raw, "wb")
        self.frames, self.bytes = 0, 0
        self.t_start, self.t_first, self.t_last = time.time(), None, None
        self.lock = threading.Lock()

    def write(self, frame):
        with self.lock:
            if self.f is None:
                return
            now = time.time()
            if self.t_first is None:
                self.t_first = now
            self.t_last = now
            self.f.write(frame)
            self.frames += 1
            self.bytes += len(frame)

    def close(self):
        with self.lock:
            if self.f is not None:
                self.f.close()
                self.f = None


class Camera:
    """rpicam-vid writing MJPEG to a pipe, started on the first viewer and stopped 3 s after the last."""

    def __init__(self, a):
        self.a = a
        self.cv = threading.Condition()
        self.frame, self.seq, self.clients = None, 0, 0
        self.proc, self.err, self.stop_timer = None, "", None
        self.frames_in_window, self.window_t0, self.fps = 0, time.time(), 0.0
        self.out_dir = Path(os.path.expanduser(a.out_dir))
        self.rec, self.rec_busy, self.rec_last, self.rec_timer, self.finish_thread = None, False, None, None, None

    # ---- recording and photos -------------------------------------------------------------------------------
    def record_start(self, name):
        name = clean_name(name)
        with self.cv:
            if self.rec is not None:
                return False, "already recording"
            if self.rec_busy:
                return False, "the last recording is still being finished"
        self.out_dir.mkdir(parents=True, exist_ok=True)
        free = shutil.disk_usage(self.out_dir).free
        if free < 1.5e9:
            return False, f"only {free / 1e9:.1f} GB free on the Pi"
        a = self.a
        info = {"name": name, "started_on_pi_clock": datetime.now().isoformat(timespec="seconds"),
                "size": [a.width, a.height], "fps_requested": a.fps, "jpeg_quality": a.quality,
                "stock_detector_boxes_drawn": bool(a.detect),
                "orientation": "as the sensor sees it (the camera is rolled 90 degrees left); turn the picture 90 degrees "
                               "anticlockwise to make it upright"}
        rec = Recorder(self.out_dir, name, info)
        self.join()  # a recording holds the camera, so closing the page does not stop it
        with self.cv:
            self.rec = rec
        self.rec_timer = threading.Timer(a.max_record_s, self.record_stop)
        self.rec_timer.start()
        return True, rec.raw.name

    def record_stop(self):
        with self.cv:
            rec, self.rec = self.rec, None
            if rec is None:
                return False
            self.rec_busy = True
        if self.rec_timer:
            self.rec_timer.cancel()
        rec.close()
        self.leave()
        self.finish_thread = threading.Thread(target=self._finish, args=(rec,))
        self.finish_thread.start()
        return True

    def _finish(self, rec):
        """Wrap the frames into an AVI by copying them (no re-encoding), write the sidecar, remove the raw file."""
        frames = rec.frames
        span = (rec.t_last - rec.t_first) if frames > 1 else 0.0
        fps = (frames - 1) / span if frames > 1 and span > 0 else float(self.a.fps)
        out = rec.dir / f"{rec.name}_rec.avi"
        result = {"file": out.name, "frames": frames, "seconds": round(frames / fps, 2), "fps_used": round(fps, 3),
                  "bytes": 0, "error": ""}
        try:
            if frames == 0:
                raise RuntimeError("no frames arrived (is the camera busy? see /status)")
            subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-f", "mjpeg", "-framerate", f"{fps:.3f}",
                            "-i", str(rec.raw), "-c", "copy", str(out)], check=True, capture_output=True, timeout=600)
            result["bytes"] = out.stat().st_size
            rec.raw.unlink()
        except Exception as e:  # keep the raw file if the wrapping failed
            result["error"] = str(getattr(e, "stderr", b"") or e)[-300:]
            result["file"] = rec.raw.name
            result["bytes"] = rec.bytes
        try:
            (rec.dir / f"{rec.name}_rec.json").write_text(json.dumps({**rec.info, **result}, indent=1))
        except OSError:
            pass
        with self.cv:
            self.rec_last, self.rec_busy = result, False

    def rec_status(self):
        with self.cv:
            rec = self.rec
            st = {"recording": rec is not None, "busy": self.rec_busy, "last": self.rec_last, "dir": str(self.out_dir),
                  "max_s": self.a.max_record_s, "elapsed": 0.0, "frames": 0, "bytes": 0}
        if rec is not None:
            st.update(elapsed=time.time() - rec.t_start, frames=rec.frames, bytes=rec.bytes)
        return st

    def photo(self, name):
        name = clean_name(name)
        with self.cv:
            frame = self.frame
        if frame is None:
            return False, "no picture yet (the camera is not running)"
        self.out_dir.mkdir(parents=True, exist_ok=True)
        path, n = self.out_dir / f"{name}_photo.jpg", 1
        while path.exists():
            n += 1
            path = self.out_dir / f"{name}_photo_{n}.jpg"
        path.write_bytes(frame)
        return True, path.name

    def command(self):
        a = self.a
        c = ["rpicam-vid", "-n", "-t", "0", "--codec", "mjpeg", "-q", str(a.quality), "--width", str(a.width),
             "--height", str(a.height), "--framerate", str(a.fps), "-o", "-"]
        if a.detect:
            c += ["--post-process-file", SSD]
        return c

    def start(self):
        with self.cv:
            if self.proc is not None and self.proc.poll() is None:
                return
            self.err = ""
            self.proc = subprocess.Popen(self.command(), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            threading.Thread(target=self.read_frames, args=(self.proc,), daemon=True).start()
            threading.Thread(target=self.read_messages, args=(self.proc,), daemon=True).start()

    def read_messages(self, proc):
        for line in proc.stderr:
            text = line.decode(errors="replace").strip()
            if text:
                self.err = (self.err + "\n" + text)[-1500:]

    def read_frames(self, proc):
        buf = b""
        while True:
            chunk = proc.stdout.read1(65536)  # read() would wait for the whole 64 KB and deliver frames in batches
            if not chunk:
                break
            buf += chunk
            while True:
                soi = buf.find(b"\xff\xd8")
                if soi < 0:
                    buf = b""
                    break
                eoi = buf.find(b"\xff\xd9", soi + 2)  # byte stuffing keeps FF D9 out of the picture data
                if eoi < 0:
                    buf = buf[soi:]
                    break
                frame, buf = buf[soi:eoi + 2], buf[eoi + 2:]
                now = time.time()
                rec = self.rec
                if rec is not None:
                    rec.write(frame)
                    if rec.frames % 150 == 0 and shutil.disk_usage(self.out_dir).free < 5e8:
                        threading.Thread(target=self.record_stop).start()  # the Pi's card is nearly full
                with self.cv:
                    self.frame, self.seq = frame, self.seq + 1
                    self.frames_in_window += 1
                    if now - self.window_t0 >= 2.0:
                        self.fps = self.frames_in_window / (now - self.window_t0)
                        self.frames_in_window, self.window_t0 = 0, now
                    self.cv.notify_all()
        proc.wait()  # reap the camera tool, or each stop leaves a defunct process behind
        with self.cv:
            self.cv.notify_all()

    def stop(self):
        with self.cv:
            if self.clients > 0 or self.proc is None:
                return
            if self.proc.poll() is None:
                self.proc.terminate()
            self.proc, self.frame = None, None

    def join(self):
        with self.cv:
            self.clients += 1
            if self.stop_timer:
                self.stop_timer.cancel()
        self.start()

    def leave(self):
        with self.cv:
            self.clients -= 1
            if self.clients <= 0:
                self.stop_timer = threading.Timer(3.0, self.stop)
                self.stop_timer.start()

    def wait_frame(self, last_seq, timeout):
        with self.cv:
            self.cv.wait_for(lambda: (self.frame is not None and self.seq != last_seq)
                             or self.proc is None or self.proc.poll() is not None, timeout)
            return self.seq, self.frame


def make_handler(cam, roll):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *args):
            pass

        def reply(self, code, ctype, body):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            path = self.path.split("?")[0]
            if path in ("/", "/index.html"):
                self.reply(200, "text/html; charset=utf-8", PAGE.replace("%ROLL%", roll).encode())
            elif path == "/status":
                running = cam.proc is not None and cam.proc.poll() is None
                text = f"camera tool running: {running}; viewers: {cam.clients}; frames per second: {cam.fps:.1f}\n{cam.err}"
                self.reply(200, "text/plain; charset=utf-8", text.encode())
            elif path == "/snapshot.jpg":
                cam.join()
                try:
                    seq, frame = cam.wait_frame(-1, 25)
                    if frame is None:
                        self.reply(503, "text/plain; charset=utf-8", ("no picture\n" + cam.err).encode())
                    else:
                        self.reply(200, "image/jpeg", frame)
                finally:
                    cam.leave()
            elif path == "/rec/status":
                self.reply(200, "application/json", json.dumps(cam.rec_status()).encode())
            elif path == "/files":
                self.files_page()
            elif path.startswith("/files/"):
                self.download(path[len("/files/"):])
            elif path == "/stream.mjpg":
                self.stream()
            else:
                self.reply(404, "text/plain", b"not found")

        def do_POST(self):
            u = urlparse(self.path)
            name = (parse_qs(u.query).get("name") or [""])[0]
            n = int(self.headers.get("Content-Length") or 0)
            if n:
                self.rfile.read(n)
            if u.path == "/rec/start":
                ok, msg = cam.record_start(name)
                out = {"ok": ok, "message": msg}
            elif u.path == "/rec/stop":
                ok = cam.record_stop()
                out = {"ok": ok, "message": "" if ok else "not recording"}
            elif u.path == "/photo":
                ok, msg = cam.photo(name)
                out = {"ok": ok, "message": msg, "dir": str(cam.out_dir)}
            else:
                self.reply(404, "text/plain", b"not found")
                return
            self.reply(200, "application/json", json.dumps(out).encode())

        def files_page(self):
            d = cam.out_dir
            items = sorted((p for p in d.iterdir() if p.is_file()), key=lambda p: p.stat().st_mtime, reverse=True) \
                if d.exists() else []
            free = shutil.disk_usage(d if d.exists() else Path.home()).free / 1e9
            rows = "".join(
                f"<tr><td><a href='/files/{p.name}' style='color:#8cf'>{p.name}</a></td>"
                f"<td style='text-align:right;padding-left:16px'>{p.stat().st_size / 1e6:.2f} MB</td>"
                f"<td style='padding-left:16px'>{datetime.fromtimestamp(p.stat().st_mtime).strftime('%H:%M:%S %d %b')}</td></tr>"
                for p in items)
            html = (f"<!doctype html><meta charset=utf-8><title>Saved files</title>"
                    f"<body style='background:#111;color:#ddd;font:14px sans-serif;padding:12px'>"
                    f"<h3>Saved on the Pi in {d}</h3><p>{len(items)} files, {free:.1f} GB free on the Pi. Pictures and videos are in "
                    f"the sensor's own orientation (sideways on this mount). From the PC: <code>bash tools/pi_camera_view/"
                    f"fetch_captures.sh</code> copies them to the repo's sources/downloads/camera_captures/ and makes upright copies."
                    f"</p><table>{rows}</table><p><a href='/' style='color:#8cf'>back to the live view</a></p>")
            self.reply(200, "text/html; charset=utf-8", html.encode())

        def download(self, name):
            p = cam.out_dir / name
            if not re.fullmatch(r"[A-Za-z0-9_.\-]+", name) or not p.is_file():
                self.reply(404, "text/plain", b"not found")
                return
            ctype = {".avi": "video/x-msvideo", ".jpg": "image/jpeg", ".json": "application/json"}.get(
                p.suffix, "application/octet-stream")
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(p.stat().st_size))
            self.send_header("Content-Disposition", ("inline" if p.suffix in (".jpg", ".json") else "attachment")
                             + f'; filename="{name}"')
            self.end_headers()
            with open(p, "rb") as f:
                while True:
                    chunk = f.read(1 << 20)
                    if not chunk:
                        break
                    self.wfile.write(chunk)

        def stream(self):
            cam.join()
            try:
                self.send_response(200)
                self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=FRAME")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                last = -1
                while True:
                    seq, frame = cam.wait_frame(last, 5)
                    if cam.proc is None or (cam.proc.poll() is not None and seq == last):
                        break
                    if frame is None or seq == last:
                        continue
                    last = seq
                    self.wfile.write(b"--FRAME\r\nContent-Type: image/jpeg\r\nContent-Length: " + str(len(frame)).encode()
                                     + b"\r\n\r\n" + frame + b"\r\n")
            except (BrokenPipeError, ConnectionResetError, OSError):
                pass
            finally:
                cam.leave()

    return Handler


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--bind", default="192.168.50.2")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=960)
    ap.add_argument("--fps", type=int, default=15)
    ap.add_argument("--quality", type=int, default=80)
    ap.add_argument("--roll", default="ccw", choices=["0", "ccw", "cw", "180"],
                    help="how the page turns the picture (default ccw: the camera is rolled 90 degrees left)")
    ap.add_argument("--detect", action="store_true", help="draw the stock on-sensor detector's boxes")
    ap.add_argument("--out-dir", default="~/camera_captures", help="where recordings and photos are saved on the Pi")
    ap.add_argument("--max-record-s", type=int, default=600, help="a recording stops by itself after this many seconds")
    a = ap.parse_args()
    cam = Camera(a)
    srv = ThreadingHTTPServer((a.bind, a.port), make_handler(cam, a.roll))
    srv.daemon_threads = True
    print(json.dumps({"url": f"http://{a.bind}:{a.port}/", "detect": a.detect, "size": [a.width, a.height],
                      "fps": a.fps}), flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        cam.record_stop()  # finish a recording in progress
        if cam.finish_thread is not None:
            cam.finish_thread.join(60)
        cam.clients = 0
        cam.stop()


if __name__ == "__main__":
    main()
