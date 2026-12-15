from pyulog import ULog
from pathlib import Path
for f in sorted(Path('/mnt/g/DroneProject/data/first-flight-review').glob('log_*.ulg')):
 u=ULog(str(f)); print(f.name,'start_boot',u.start_timestamp/1e6,'last',u.last_timestamp/1e6,'duration',(u.last_timestamp-u.start_timestamp)/1e6)
 for x in u.data_list:
  if x.name in ['actuator_armed','vehicle_status','action_request']:
   print(x.name,list(x.data.keys()))
