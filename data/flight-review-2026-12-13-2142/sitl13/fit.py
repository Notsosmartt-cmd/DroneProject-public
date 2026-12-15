from pathlib import Path
p=Path('run.sh')
s=p.read_text().replace('ip link set lo up','mount -t tmpfs tmpfs /tmp\nip link set lo up').replace('export GZ_PARTITION','if [[ $CASE != stock* ]]; then export YAW_MODEL_DIR="$PWD/fit"; fi\nexport GZ_PARTITION').replace('sleep 9','sleep 4')
p.write_text(s)
import shutil
src=Path('../../flight-review-2026-12-12-1333/yaw-models/uniform_forward10/qav250')
out=Path('fit/qav250')
out.mkdir(parents=True,exist_ok=True)
shutil.copy(src/'model.config',out)
s=(src/'model.sdf').read_text()
assert s.count('<motorConstant>1.3007e-06')==4
(out/'model.sdf').write_text(s.replace('<motorConstant>1.3007e-06','<motorConstant>2.08112e-06'))
