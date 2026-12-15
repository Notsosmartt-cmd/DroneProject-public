from pymavlink.dialects.v20 import common as mav
from pathlib import Path
p=Path('/mnt/c/Users/you/Documents/QGroundControl/Telemetry/2026-12-12 12-37-52.tlog')
parser=mav.MAVLink(None);parser.robust_parsing=True
items=[];counts={}
with p.open('rb') as f:
 f.seek(max(0,p.stat().st_size-25_000_000))
 while b:=f.read(65536):
  for m in parser.parse_buffer(b) or []:
   k=m.get_type();counts[k]=counts.get(k,0)+1
   if k=='STATUSTEXT':items.append(str(m.text))
print('Counts',sorted(counts.items(),key=lambda x:-x[1])[:15]);print('Last statuses:')
for x in items[-100:]:print(x)
