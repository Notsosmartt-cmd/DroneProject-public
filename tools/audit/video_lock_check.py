"""Who the node's lock is on, frame by frame, against a video test clip's truth (problem D10, 2026-12-11).

    cd <clip folder>; python -I tools/audit/video_lock_check.py <run>_vision.csv [...]

The vision log comes from the node's own pipeline run on the clip (`vision_replay <config> video_path=<clip>.avi`, see
tools/score_video_node.sh). A frame counts as on the target when the locked track's centre lies inside the target's
visible box in truth.json, on someone else when it lies in another person's box only.
"""
import csv, json, sys
truth = {f['frame']: f for f in json.load(open('truth.json'))['frames']}
for name in sys.argv[1:]:
    on = wrong = none = 0
    for r in csv.DictReader(open(name)):
        fr = int(r['seq']); lid = r['locked_id']
        t = truth.get(fr)
        if not t: continue
        tgt = next((p for p in t['people'] if p['target'] and p.get('box_visible')), None)
        if lid in ('', '-1'):
            none += 1; continue
        trk = {x.split(':')[0]: x.split(':') for x in r['tracks'].split('|') if x}
        if lid not in trk: none += 1; continue
        cx, cy = float(trk[lid][1]), float(trk[lid][2])
        best = None
        for p in t['people']:
            b = p.get('box_visible')
            if b and b[0] <= cx <= b[2] and b[1] <= cy <= b[3]:
                if best is None or p['target']: best = p
        if best is not None and best['target']: on += 1
        else: wrong += 1
    print(name.split('/')[-1], 'locked on the target', on, 'on someone else', wrong, 'no lock', none)
