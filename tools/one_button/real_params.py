"""The real Pixhawk's settings for the simulator (wiki problem S28, step 1).

    python3 -I tools/one_button/real_params.py [FILE]          prints what is taken and what is left out
    from real_params import load;  load() -> {name: value}

Takes from the saved QGroundControl file only what shapes the flight; leaves out calibrations, ports, board rotation, sensor
set-up and the motor outputs, which belong to the real hardware. CHANGED holds what was set on the Pixhawk after the file was
saved (finding 186). The rotor positions in the file are
+-1 m, the real ones +-0.088 m: they are taken as saved, since that is what the real drone flies with.
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FILE = REPO / "data/flight-review-2026-12-12-1333/pixhawk-after-tilt10-post-reboot-2026-12-13.params"
TAKE = ("MC_", "MPC_", "MIS_", "COM_", "NAV_", "EKF2_", "GF_", "LNDMC_", "RC_MAP_", "THR_MDL_FAC", "CA_ROTOR", "RTL_")
SKIP = ("EKF2_MULTI", "EKF2_SEL", "COM_FLIGHT_UUID", "COM_POWER_COUNT", "COM_ARM_HFLT", "COM_ARM_SDCARD", "COM_ARM_BAT", "COM_ARM_IMU", "COM_CPU_MAX",
        "COM_ARM_CHK", "COM_PREARM_MODE", "MC_AT_")
CHANGED = {"EKF2_HGT_REF": 0}


def load(path=FILE):
    out = {}
    for line in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        p = line.split()
        if line.startswith("#") or len(p) < 5:
            continue
        name, value, kind = p[2], p[3], int(p[4])
        if name.startswith(TAKE) and not name.startswith(SKIP):
            out[name] = float(value) if kind == 9 else int(float(value))
    return {**out, **CHANGED}


if __name__ == "__main__":
    f = sys.argv[1] if len(sys.argv) > 1 else FILE
    got = load(f)
    names = [l.split()[2] for l in Path(f).read_text(encoding="utf-8", errors="replace").splitlines() if not l.startswith("#") and len(l.split()) > 4]
    print(len(got), "taken:", " ".join(sorted(got)))
    print(len(names) - len(got), "left out, by first letters:", " ".join(sorted({n.split("_")[0] for n in names if n not in got})))
