"""Totals of a real_chain_models.sh log, a model a line.   python -I tools/audit/real_chain_totals.py LOG
On the wearer: share of the seconds in which the wearer is in view that the lock is on them. On others: seconds locked on somebody else."""
import re
import sys

name, T = None, {}
for line in open(sys.argv[1], encoding="utf-8", errors="replace"):
    if m := re.match(r"== (\S+)\s*$", line):
        name = m.group(1); T[name] = [0, 0, 0, {}]
    elif name and (m := re.match(r"(IMG_\d+): .*wearer visible (\d+) .*locked on them (\d+) .*on somebody else (\d+)", line)):
        v, o, s = map(int, m.groups()[1:]); t = T[name]; t[0] += v; t[1] += o; t[2] += s; t[3][m.group(1)[4:]] = f"{o}/{v},{s}"
for n, (v, o, s, d) in T.items():
    print(f"{n:22s} on the wearer {100 * o / max(v, 1):5.1f}%  on others {s:4d} s  ({len(d)} clips: {d})")
