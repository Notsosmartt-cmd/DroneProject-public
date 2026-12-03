"""Run env_test.py on each scene, recording time and the rise in graphics memory.

    python run_env_tests.py [--stills 10] [scene ...]
"""
import argparse
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

from env_scenes import SCENES

HERE = Path(__file__).resolve().parent
ENVIRONMENTS = HERE.parent / "environments"
BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"


def graphics_memory():
    out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True)
    return int(out.stdout.split()[0])


args = argparse.ArgumentParser()
args.add_argument("scenes", nargs="*", default=list(SCENES))
args.add_argument("--stills", type=int, default=10)
args = args.parse_args()

for name in args.scenes:
    folder = ENVIRONMENTS / name
    (folder / "test").mkdir(exist_ok=True)
    before, peak, running = graphics_memory(), [0], [True]

    def watch():
        while running[0]:
            peak[0] = max(peak[0], graphics_memory())
            time.sleep(1)

    thread = threading.Thread(target=watch)
    thread.start()
    start = time.time()
    with open(folder / "test" / "log.txt", "w", encoding="utf-8") as log:
        try:
            code = subprocess.run([BLENDER, "--background", "--disable-autoexec", str(folder / "scene.blend"),
                                   "--python-exit-code", "1", "--python", str(HERE / "env_test.py"), "--", "--stills", str(args.stills)],
                                  stdout=log, stderr=subprocess.STDOUT, timeout=2400).returncode
        except subprocess.TimeoutExpired:
            code = "timeout"
    running[0] = False
    thread.join()
    result = {"scene": name, "exit": code, "total_s": round(time.time() - start, 1), "graphics_memory_before_mb": before,
              "graphics_memory_rise_mb": peak[0] - before}
    (folder / "test" / "run.json").write_text(json.dumps(result, indent=1))
    print(json.dumps(result), flush=True)
