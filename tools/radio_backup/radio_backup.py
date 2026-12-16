"""Copy everything on the RadioMaster Pocket's card to the PC and prove the copy. Never writes to the radio.

    python -I tools/radio_backup/radio_backup.py            finds the radio (USB Storage mode) and backs it up
    python -I tools/radio_backup/radio_backup.py --compare  what is different on the radio since the newest backup
How-to and rollback: tools/radio_backup/README.md. Backups: B:/DroneRadio-Backups/<date_time>/ (card/, SHA256SUMS.txt).
"""
import argparse
import hashlib
import shutil
import string
import sys
import time
from pathlib import Path

SKIP = {"System Volume Information", "$RECYCLE.BIN"}


def digest(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sums(root):
    return {p.relative_to(root).as_posix(): digest(p) for p in sorted(root.rglob("*")) if p.is_file() and not SKIP & set(p.relative_to(root).parts)}


def find():
    got = [Path(f"{d}:/") for d in string.ascii_uppercase if Path(f"{d}:/RADIO/radio.yml").exists() and Path(f"{d}:/MODELS").is_dir()]
    if len(got) != 1:
        sys.exit(f"{len(got)} radio cards found. Plug the radio in while it is on and choose 'USB Storage (SD)' on its screen.")
    return got[0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="src", type=Path)
    ap.add_argument("--to", type=Path, default=Path("B:/DroneRadio-Backups"))
    ap.add_argument("--compare", action="store_true")
    a = ap.parse_args()
    src = a.src or find()
    if a.compare:
        last = sorted(d for d in a.to.iterdir() if (d / "SHA256SUMS.txt").exists())[-1]
        old = dict(reversed(l.split("  ", 1)) for l in (last / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines())
        new = sums(src)
        print("against", last)
        for n in sorted(set(old) | set(new)):
            if old.get(n) != new.get(n):
                print("  gone   " if n not in new else "  new    " if n not in old else "  changed", n)
        return
    out = a.to / time.strftime("%Y-%m-%d_%H%M%S")
    before = sums(src)
    need = [n for n in before if n == "RADIO/radio.yml" or (n.startswith("MODELS/") and n.endswith(".yml"))]
    if "RADIO/radio.yml" not in need or len(need) < 2:
        sys.exit("no radio.yml or no model file on the card: nothing backed up")
    if "calib:" not in (src / "RADIO/radio.yml").read_text(encoding="utf-8", errors="replace"):
        sys.exit("radio.yml holds no calibration: nothing backed up")
    for n in before:
        (out / "card" / n).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / n, out / "card" / n)
    if sums(out / "card") != before:
        sys.exit(f"THE COPY DIFFERS FROM THE CARD: do not trust {out}")
    (out / "SHA256SUMS.txt").write_text("".join(f"{h}  {n}\n" for n, h in before.items()), encoding="utf-8")
    print(f"backed up and checked: {len(before)} files, {sum(1 for n in need if n.startswith('MODELS/'))} model-folder files, stick calibration included\n{out}")


if __name__ == "__main__":
    main()
