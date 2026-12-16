"""How many stills of a batch are still to render, counted from its records and its pictures.

    python -I stills_left.py VERSION SIZE BATCH [--repair]

--repair (only while nothing renders into the batch): a stop of the PC leaves files that are empty of content. Broken record files
are deleted, and a still whose picture or identification pass cannot be read loses its record and its files, so the queue makes it
again from the same seed. The last line printed is the count.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from batch_sizes import HERE, plan  # noqa: E402
from render_queue import recorded  # noqa: E402


def whole(p):
    """A PNG with its first and last bytes in place and data in between."""
    if not p.exists() or p.stat().st_size < 1000:
        return False
    b = p.read_bytes()
    return b[:4] == b"\x89PNG" and b[-8:] == b"IEND\xaeB`\x82" and b.count(0, len(b) // 2, len(b) // 2 + 4096) < 4000


def main():
    repair = "--repair" in sys.argv
    cmd, _ = plan(*[a for a in sys.argv[1:] if not a.startswith("--")][:3], 0)
    out, left = HERE / cmd[3], 0
    for job in (c for c in cmd[4:] if c.count(":") == 2 and not c.startswith("--")):
        scene, n, _seed = job.split(":")
        d = out / "frames" / scene
        have = recorded(d) if d.exists() else set()
        bad = {f for f in have if not (whole(d / f"{f}.png") and whole(d / f"id_{f[-4:]}.png"))}
        if repair and d.exists():
            for j in [d / "meta.json", *d.glob("meta_part_*.json")]:
                if not j.exists():
                    continue
                try:
                    r = json.loads(j.read_text())
                except ValueError:
                    print(f"{scene}/{j.name}: not readable, deleted")
                    j.unlink()
                    continue
                keep = [m for m in r["images"] if m["file"] not in bad]
                if len(keep) < len(r["images"]):
                    r["images"] = keep
                    j.write_text(json.dumps(r, indent=1))
            for f in bad:
                print(f"{scene}/{f}: picture not whole, to be made again")
                (d / f"{f}.png").unlink(missing_ok=True)
                (d / f"id_{f[-4:]}.png").unlink(missing_ok=True)
            have = recorded(d)
            bad = set()
        left += sum(f"still_{i:04d}" not in have - bad for i in range(int(n)))
    print(left)


if __name__ == "__main__":
    main()
