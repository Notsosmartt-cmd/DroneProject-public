from pyulog import ULog
from pathlib import Path
for i in [23,30,32,34]:
 p=next(Path('.').glob('*/log_'+str(i)+'.ulg'));u=ULog(str(p));print(i,'firmware',u.msg_info_dict.get('ver_sw'),'ESC/RPM topics',[(d.name,d.multi_id) for d in u.data_list if 'esc_status' in d.name or 'rpm' in d.name]); print('PWM',[(k,v) for k,v in u.initial_parameters.items() if k in ('PWM_AUX_TIM0','PWM_AUX_TIM1','DSHOT_CONFIG','DSHOT_TEL_CFG')])
