"""Audit record: run the data and model checks and keep what each one printed, with the time it ran.

    python -I tools/audit/record.py                      (every check below)
    python -I tools/audit/record.py data_splits lock_replay

Writes tools/audit/results/<date>/<check>.txt (kept in git). Each file starts with the command, the start and end time
(local, with the UTC offset), the last commit and the exit status, then everything the check printed. A check run again
on the same day gets a new file (<check>_<HHMMSS>.txt); nothing is overwritten. The checks read the pools in place and
write only to sim/shirt_render/runs/audit/ (git-ignored). The five seed trainings and the 320 px video test are not run
from here (they take longer); their commands are in the wiki page synthesis/drone-audit-2026-12-08.
"""
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
CHECKS = {
    "data_splits": ["data_splits.py"],
    "render_integrity": ["render_integrity.py"],
    "classifier_rescore": ["classifier_rescore.py", "score"],
    "classifier_spec_limits": ["classifier_spec_limits.py"],
    "classifier_crop_check": ["classifier_crop_check.py"],
    "lock_replay": ["lock_replay.py"],
    "lock_detail": ["lock_detail.py", "v31a_det1280", "v31a_det416_5fps"],
}
ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")


def now():
    return datetime.now().astimezone()


def clean(text):
    """Drop colour codes and the overwritten states of progress bars (keep what follows the last carriage return)."""
    lines = []
    for line in ANSI.sub("", text).replace("\r\n", "\n").split("\n"):
        lines.append(line.rsplit("\r", 1)[-1].rstrip())
    return "\n".join(lines).strip() + "\n"


def main():
    names = sys.argv[1:] or list(CHECKS)
    unknown = [n for n in names if n not in CHECKS]
    if unknown:
        sys.exit(f"unknown check: {', '.join(unknown)} (known: {', '.join(CHECKS)})")
    commit = subprocess.run(["git", "-C", str(REPO), "log", "-1", "--format=%h %cI"], capture_output=True, text=True).stdout.strip()
    out_dir = HERE / "results" / now().strftime("%Y-%m-%d")
    out_dir.mkdir(parents=True, exist_ok=True)
    failed = 0
    for name in names:
        args = CHECKS[name]
        start = now()
        run = subprocess.run([sys.executable, "-I", str(HERE / args[0]), *args[1:]], cwd=REPO, capture_output=True,
                             text=True, encoding="utf-8", errors="replace")
        end = now()
        path = out_dir / f"{name}.txt"
        if path.exists():
            path = out_dir / f"{name}_{start.strftime('%H%M%S')}.txt"
        head = [
            f"check:    {name}",
            f"command:  python -I tools/audit/{' '.join(args)}",
            f"started:  {start.isoformat(timespec='seconds')}",
            f"finished: {end.isoformat(timespec='seconds')}  ({(end - start).total_seconds():.0f} s)",
            f"commit:   {commit} (working tree as it stood at the start time)",
            f"exit:     {run.returncode}",
            "-" * 100,
        ]
        body = clean(run.stdout)
        if run.returncode != 0 and run.stderr.strip():
            body += "\n[stderr]\n" + clean(run.stderr)
        path.write_text("\n".join(head) + "\n" + body, encoding="utf-8")
        failed += run.returncode != 0
        print(f"{name}: exit {run.returncode}, {start.strftime('%H:%M:%S')}-{end.strftime('%H:%M:%S')}, {path.relative_to(REPO).as_posix()}", flush=True)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
