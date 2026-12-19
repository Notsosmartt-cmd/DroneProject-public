"""extract.py's .npz files as plain binary for library.cpp:  python3 -P rows2bin.py IN_DIR OUT_DIR"""
import glob
import os
import sys

import numpy as np

os.makedirs(sys.argv[2], exist_ok=True)
for f in glob.glob(sys.argv[1] + "/*.npz"):
    z = np.load(f)
    with open(f"{sys.argv[2]}/{os.path.basename(f)[:-4]}.bin", "wb") as o:
        o.write(np.array([len(z["pic"]), len(z["sh"])], np.int32).tobytes() + z["pic"].astype(np.float32).tobytes() + z["sh"].astype(np.float32).tobytes())
    with open(f"{sys.argv[2]}/{os.path.basename(f)[:-4]}.drone", "wb") as o:
        o.write(np.array([len(z["drone"])], np.int32).tobytes() + z["drone"].astype(np.float32).tobytes())
    with open(f"{sys.argv[2]}/{os.path.basename(f)[:-4]}.start", "w") as o:
        o.write(f"{float(z['start'])}\n")
