#!/usr/bin/env python3
"""The project's working notes as small linked pages in the wiki, one thing per page, found by id.

Three kinds of page live under wiki/projects/drone/ (rules: wiki/AGENTS.md):
  problems/   one page per open problem or data candidate: L (lock), F (follow), S (simulator), D (data and models),
              C (data candidates, fixed in the stills), H (bench and first flights), P (records and process)
  rounds/     one page per round of the iteration loop, R001, R002, ...: a linked list (each page names the round
              before it and the round after it); the last one is where the work stands
  findings/   one page per audit finding, by number

    python -I tools/wiki_nodes.py list [--node problem|round|finding] [--status open] [--area follow]
    python -I tools/wiki_nodes.py path F2                    the file of a page, by id (F2, R003, 79)
    python -I tools/wiki_nodes.py new problem L10 "Short title" --area lock [--lane "replay, then Gazebo"]
    python -I tools/wiki_nodes.py new round "Short title" --kind logic      next number; linked to the last round
    python -I tools/wiki_nodes.py new finding "One-sentence finding"        next number
    python -I tools/wiki_nodes.py set F2 status=done [key=value ...]        change header fields; stamps `updated`
    python -I tools/wiki_nodes.py index                      rebuild the three index pages and check the links
    python -I tools/wiki_nodes.py check                      the checks alone; exit 1 on a fault
    python -I tools/wiki_nodes.py health                     check plus the upkeep warnings (wiki/AGENTS.md, "Keeping the
                                                             vault healthy"); run it at the start and end of a session
    python -I tools/wiki_nodes.py health --accept            after a deliberate edit of a long file: record its new size

A page is identified by its id, never by its date: dates are fields. A plan or result that is replaced keeps its page
with `status: superseded` and a link to what replaced it. After adding or changing pages run `index`, then
`obsidian-wiki memory index --vault "G:\\DroneProject\\wiki"`.
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
VAULT = REPO / "wiki"
BASE = VAULT / "projects" / "drone"
FOLDERS = {"problem": "problems", "round": "rounds", "finding": "findings"}
AREAS = {"L": "lock", "F": "follow", "S": "simulator", "D": "data", "C": "data-candidate", "H": "bench", "P": "records"}
AREA_TITLES = [("lock", "The lock and the identity check (the node)"), ("follow", "The follow at the goal distance"),
               ("simulator", "The simulator"), ("data", "Data and models"), ("data-candidate", "Data candidates (fixed in the stills)"),
               ("bench", "The bench and the first flights"), ("records", "Records and process")]
STATUSES = {"problem": ("found", "open", "in-progress", "waiting", "done", "dropped"), "round": ("planned", "running", "done"),
            "finding": ("recorded", "corrected", "superseded")}


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def slug(text, words=7):
    s = re.sub(r"[`'\u2019\"]", "", text.lower())
    parts = [w for w in re.split(r"[^a-z0-9.]+", s) if w]
    return "-".join(p.strip(".").replace(".", "-") for p in parts[:words] if p.strip("."))


def read_head(path):
    """Header fields of a page as plain strings (folded scalars joined), and the body."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}, text
    end = text.index("\n---", 4)
    head, body = text[4:end], text[end + 4:].lstrip("\n")
    out, key = {}, None
    for line in head.split("\n"):
        m = re.match(r"^([A-Za-z_]+):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            out[key] = "" if val in (">-", "|", ">") else val.strip('"')
        elif key and line.startswith("  ") and not line.strip().startswith("- "):
            out[key] = (out[key] + " " + line.strip()).strip()
    return out, body


def link(path, label=None):
    rel = path.relative_to(VAULT).with_suffix("").as_posix()
    return f"[[{rel}|{label}]]" if label else f"[[{rel}]]"


def head_text(fields):
    """Header in a fixed order. fields: dict; title and summary are written as folded scalars."""
    order = ["title", "category", "tags", "node", "id", "seq", "number", "area", "kind", "status", "call", "lane", "track", "blocked_by", "found_in", "taken_into", "verdict_for", "prev", "next",
             "replaces", "superseded_by", "when", "relationships", "sources", "created", "updated", "summary", "provenance",
             "base_confidence", "lifecycle", "lifecycle_changed"]
    lines = ["---"]
    for k in order:
        if k not in fields or fields[k] in (None, ""):
            continue
        v = fields[k]
        if k in ("title", "summary"):
            lines += [f"{k}: >-", f"  {v}"]
        elif k == "relationships":
            lines.append("relationships:")
            for target, typ in v:
                lines += [f'  - target: "{target}"', f"    type: {typ}"]
        elif k == "sources":
            lines.append("sources:")
            lines += [f'  - "{s}"' for s in v]
        elif k == "provenance":
            lines += ["provenance:", "  extracted: 0.8", "  inferred: 0.15", "  ambiguous: 0.05"]
        elif k in ("prev", "next", "replaces", "superseded_by", "blocked_by"):
            lines.append(f'{k}: "{v}"')
        else:
            lines.append(f"{k}: {v}")
    return "\n".join(lines + ["---", ""])


def base_fields(title, node, ident, tags, summary, sources, created=None):
    t = now()
    return {"title": title, "category": "projects", "tags": "[" + ", ".join(tags) + "]", "node": node, "id": ident,
            "sources": sources, "created": created or t, "updated": t, "summary": summary[:300], "provenance": True,
            "base_confidence": 0.7, "lifecycle": "draft", "lifecycle_changed": t[:10]}


def pages(node=None):
    out = []
    for kind, folder in FOLDERS.items():
        if node and kind != node:
            continue
        for p in sorted((BASE / folder).glob("*.md")):
            h, _ = read_head(p)
            if h.get("node") == kind:
                out.append((p, h))
    return out


def find(ident):
    want = ident.upper().lstrip("#")
    for p, h in pages():
        pid = h.get("id", "").upper()
        if pid == want or (h["node"] == "finding" and want.isdigit() and pid == str(int(want))):
            return p, h
    raise SystemExit(f"no page with id {ident}")


def is_ready(h):
    """A problem an agent can work now: software, not finished, waiting for nothing."""
    return (h.get("node") == "problem" and h.get("track") == "software" and h.get("status") in ("open", "in-progress")
            and not h.get("blocked_by"))


def key_of(h):
    m = re.match(r"([A-Za-z]*)(\d+)", h.get("id", ""))
    return (m.group(1), int(m.group(2))) if m else ("", 0)


def write_page(path, fields, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(head_text(fields) + "\n" + body.rstrip("\n") + "\n", encoding="utf-8", newline="\n")


def set_fields(path, changes):
    text = path.read_text(encoding="utf-8")
    end = text.index("\n---", 4)
    head, rest = text[:end], text[end:]
    changes = dict(changes, updated=now())
    for k, v in changes.items():
        val = f'"{v}"' if k in ("prev", "next", "replaces", "superseded_by", "blocked_by") else v
        if re.search(rf"(?m)^{k}:.*$", head):
            head = re.sub(rf"(?m)^{k}:.*$", f"{k}: {val}", head, count=1)
        else:
            head = re.sub(r"(?m)^(sources:)", f"{k}: {val}\n\\1", head, count=1)
    path.write_text(head + rest, encoding="utf-8", newline="\n")


# ---- new pages ---------------------------------------------------------------------------------------------------

def new_problem(ident, title, area=None, lane="", body=None, status="open", sources=None, summary=None, rel=None,
                track=None, blocked_by="", found_in=""):
    area = area or AREAS.get(re.match(r"[A-Za-z]+", ident).group(0).upper(), "records")
    track = track or ("hardware" if area == "bench" else "software")
    path = BASE / "problems" / f"{ident}-{slug(title)}.md"
    f = base_fields(f"{ident}: {title}", "problem", ident, ["drone", "problem", area], summary or title,
                    sources or ["conversation"])
    f.update(area=area, status=status, lane=lane, track=track, blocked_by=blocked_by)
    if found_in:
        f.update(status="found", found_in=found_in)    # logged while iterating; evaluated at the end of the chain
    if rel:
        f["relationships"] = rel
    write_page(path, f, body or f"# {ident}: {title}\n\n## Problem and evidence\n\n## Fix\n\n## Test and pass mark\n\n## History\n")
    return path


def new_round(title, kind, body=None, status="planned", call="", seq=None, summary=None, sources=None, when=None):
    rounds = sorted(pages("round"), key=lambda ph: int(ph[1].get("seq", 0)))
    seq = seq or (int(rounds[-1][1]["seq"]) + 1 if rounds else 1)
    ident = f"R{seq:03d}"
    path = BASE / "rounds" / f"{ident}-{slug(title)}.md"
    f = base_fields(f"{ident}: {title}", "round", ident, ["drone", "round", kind], summary or title, sources or ["conversation"])
    f.update(seq=seq, kind=kind, status=status, call=call, when=when)
    if rounds:
        prev_path = rounds[-1][0]
        f["prev"] = link(prev_path)
        set_fields(prev_path, {"next": link(path)})
    write_page(path, f, body or (f"# {ident}: {title}\n\n## What changes and why\n\n## How it is judged\n\n## What ran\n\n"
                                 "## Results\n\n## Call\n\n## Problems touched\n\n## Outputs\n"))
    return path


def new_finding(title, body=None, number=None, when="", summary=None, sources=None, section=""):
    found = pages("finding")
    number = number or (max(int(h["number"]) for _p, h in found) + 1 if found else 1)
    path = BASE / "findings" / f"finding-{number:03d}-{slug(title, 6)}.md"
    f = base_fields(f"Finding {number}: {title}", "finding", str(number), ["drone", "finding", "audit"], summary or title,
                    sources or ["conversation"])
    f.update(number=number, status="recorded", when=when)
    write_page(path, f, body or f"# Finding {number}: {title}\n\n## What was found\n\n## Record\n\n## Leads to\n")
    return path


# ---- index pages and checks --------------------------------------------------------------------------------------

def index_head(title, summary, stem):
    f = base_fields(title, "index", stem, ["drone", "index"], summary, ["local: tools/wiki_nodes.py"], created="2026-12-09T23:00:00Z")
    f["generated_by"] = "tools/wiki_nodes.py index"
    text = head_text(f)
    return text.replace("---\n", "---\ngenerated_by: tools/wiki_nodes.py index\n", 1)


def short(title):
    return re.sub(r"^(Finding \d+|[A-Z]\d+|R\d+):\s*", "", title)


def build_index():
    hub = link(BASE / "drone-project-overview.md", "project hub")
    # problems
    probs = pages("problem")
    lines = [index_head("Problems: every open problem and data candidate, by id",
                        "Index of the problem pages: one page per problem with its evidence, fix, test and status. Rebuilt by tools/wiki_nodes.py index; do not edit by hand.", "problems"),
             "# Problems", "",
             f"One page per problem. Open one by id: `python -I tools/wiki_nodes.py path F2`. Add one: `new problem`. This page is rebuilt by `tools/wiki_nodes.py index`; edit the problem pages, not this one. Back to the {hub}; the order of work is {link(BASE / 'plan' / 'work-order.md', 'the work order')}.", ""]
    counts = {}
    for _p, h in probs:
        counts[h.get("status", "?")] = counts.get(h.get("status", "?"), 0) + 1
    lines += ["**Now:** " + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())) + f" ({len(probs)} pages).", ""]
    live = [h for _p, h in probs if h.get("status") in ("found", "open", "in-progress", "waiting")]
    n_ready = sum(1 for h in live if is_ready(h))
    n_soft_blocked = sum(1 for h in live if h.get("track") == "software" and not is_ready(h))
    n_hard = sum(1 for h in live if h.get("track") == "hardware")
    lines += [f"**Who can close them:** {n_ready} software and ready for an agent, {n_soft_blocked} software but waiting (for the owner's yes or for hardware), "
              f"{n_hard} hardware (the owner's hands). The two lists: {link(BASE / 'plan' / 'work-order-software.md', 'software work order')}, "
              f"{link(BASE / 'plan' / 'work-order-hardware.md', 'hardware work order')}.", ""]
    for area, heading in AREA_TITLES:
        rows = sorted((ph for ph in probs if ph[1].get("area") == area), key=lambda ph: key_of(ph[1]))
        if not rows:
            continue
        lines += [f"## {heading}", "", "| Id | Problem | Status | Who | Waits for | Tested in |", "|---|---|---|---|---|---|"]
        for p, h in rows:
            lines.append(f"| {link(p, h['id'])} | {short(h.get('title', ''))} | {h.get('status', '')} | {h.get('track', '')} | "
                         f"{h.get('blocked_by', '')} | {h.get('lane', '')} |")
        lines.append("")
    (BASE / "problems" / "problems.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    # rounds
    rounds = sorted(pages("round"), key=lambda ph: int(ph[1].get("seq", 0)))
    lines = [index_head("Rounds: the iteration loop's rounds in order",
                        "Index of the round pages, a linked list from the first round to the latest; the latest is where the work stands. Rebuilt by tools/wiki_nodes.py index.", "rounds"),
             "# Rounds", "",
             f"One page per round of {link(BASE / 'plan' / 'iteration-loop.md', 'the iteration loop')}, in order; each page links the round before and after it. "
             f"Start a round with `python -I tools/wiki_nodes.py new round \"title\" --kind logic|simulator|data|model|measure`. Rebuilt by `tools/wiki_nodes.py index`. Back to the {hub}.", ""]
    if rounds:
        last = rounds[-1]
        lines += [f"**Latest:** {link(last[0], last[1]['id'])} ({last[1].get('status', '')}): {short(last[1].get('title', ''))}", ""]
    lines += ["| Round | What | Kind | Status | Call |", "|---|---|---|---|---|"]
    for p, h in rounds:
        lines.append(f"| {link(p, h['id'])} | {short(h.get('title', ''))} | {h.get('kind', '')} | {h.get('status', '')} | {h.get('call', '')} |")
    (BASE / "rounds" / "rounds.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    # findings
    finds = sorted(pages("finding"), key=lambda ph: int(ph[1].get("number", 0)))
    lines = [index_head("Findings: every audit finding, by number",
                        "Index of the finding pages: one page per measured finding with its figures and saved outputs. Rebuilt by tools/wiki_nodes.py index.", "findings"),
             "# Findings", "",
             f"One page per finding, by number. Open one: `python -I tools/wiki_nodes.py path 79`. Add one: `new finding`. A finding that is later corrected keeps its page; the correction is written into it with its time. Rebuilt by `tools/wiki_nodes.py index`. Back to the {hub}.", "",
             "| No. | Finding | When | Status |", "|---|---|---|---|"]
    for p, h in finds:
        lines.append(f"| {link(p, h['number'])} | {short(h.get('title', ''))} | {h.get('when', '')} | {h.get('status', '')} |")
    (BASE / "findings" / "findings.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    return len(probs), len(rounds), len(finds)


def check():
    bad = []
    seen = {}
    for p, h in pages():
        ident = (h["node"], h.get("id", ""))
        if ident in seen:
            bad.append(f"two pages with id {h.get('id')}: {seen[ident].name}, {p.name}")
        seen[ident] = p
        st = h.get("status", "")
        if st not in STATUSES[h["node"]]:
            bad.append(f"{p.name}: status {st!r} is not one of {', '.join(STATUSES[h['node']])}")
        text = p.read_text(encoding="utf-8")
        for target in re.findall(r"\[\[([^\]|#]+)", text):
            if not (VAULT / (target + ".md")).exists() and not (VAULT / target).exists():
                bad.append(f"{p.name}: link to a page that does not exist: {target}")
    rounds = sorted(pages("round"), key=lambda ph: int(ph[1].get("seq", 0)))
    for k, (p, h) in enumerate(rounds):
        want_prev = link(rounds[k - 1][0]) if k else ""
        want_next = link(rounds[k + 1][0]) if k + 1 < len(rounds) else ""
        if h.get("prev", "") != want_prev:
            bad.append(f"{p.name}: prev is {h.get('prev', '') or 'empty'}, should be {want_prev or 'empty'}")
        if h.get("next", "") != want_next:
            bad.append(f"{p.name}: next is {h.get('next', '') or 'empty'}, should be {want_next or 'empty'}")
        if int(h.get("seq", 0)) != k + 1:
            bad.append(f"{p.name}: seq {h.get('seq')} breaks the order (expected {k + 1})")
    for line in bad:
        print("FAULT " + line)
    print(f"{len(seen)} pages checked, {len(bad)} fault(s)")
    return 1 if bad else 0


LONG_FILES = ["docs/SIM_SETUP.md", "docs/STAGED_PLAN.md", "docs/SIM_PLAN.md", "docs/DATA_POOLS.md", "STATUS.md",
              "wiki/synthesis/drone-audit-2026-12-08.md", "wiki/projects/drone/drone-project-overview.md"]
SIZES = VAULT / "_meta" / "long-files.json"
PAGE_MAX_CHARS, LINE_MAX_CHARS, GROW_MAX_LINES, STALE_DAYS = 14000, 2500, 12, 14
NL = chr(10)


def health(accept=False):
    """The checks of check(), plus warnings about upkeep. Faults make the exit code 1; warnings do not."""
    import json
    faults = check()
    warn = []
    today = datetime.datetime.now(datetime.timezone.utc)
    allp = pages()
    for p, h in allp:
        text = p.read_text(encoding="utf-8")
        body = text[text.index(NL + "---", 4) + 4:]
        if len(text) > PAGE_MAX_CHARS:
            warn.append(f"{p.name}: {len(text):,} characters; a page past about {PAGE_MAX_CHARS:,} is two things, split it")
        longest = max((len(l) for l in body.split(NL)), default=0)
        if longest > LINE_MAX_CHARS:
            warn.append(f"{p.name}: a line of {longest:,} characters; break it into a list or a table")
        if "@@" in body or "TODO" in body:
            warn.append(f"{p.name}: a placeholder (@@ or TODO) was left in")
        if h["node"] == "problem":
            need = ("## Candidate", "## Evidence", "## Tested so far") if h.get("area") == "data-candidate" else ("## Problem and evidence", "## Fix", "## Test and pass mark")
            for sec in need + ("## History",):
                start = body.find(sec + NL)
                nxt = body.find(NL + "## ", start + 1) if start >= 0 else -1
                inside = body[start + len(sec):nxt if nxt >= 0 else len(body)] if start >= 0 else ""
                if not inside.strip():
                    warn.append(f"{p.name}: section \"{sec[3:]}\" is missing or empty")
            if h.get("status") == "in-progress":
                try:
                    age = (today - datetime.datetime.strptime(h.get("updated", ""), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)).days
                    if age > STALE_DAYS:
                        warn.append(f"{p.name}: in-progress and untouched for {age} days; add a History line or set its status")
                except ValueError:
                    pass
    rounds = sorted(pages("round"), key=lambda ph: int(ph[1].get("seq", 0)))
    for k, (p, h) in enumerate(rounds):
        last = k == len(rounds) - 1
        if h.get("status") != "done" and not last:
            warn.append(f"{p.name}: status {h.get('status')} but a later round exists; close it with its results and a call")
        if h.get("status") == "done" and not h.get("call"):
            warn.append(f"{p.name}: done without a call (adopted, rejected, needs data)")
    # A plan before the work (wiki/AGENTS.md, 2026-12-15): a round that is planned or running touches only problems with a
    # Plan section, and the files a Plan names exist unless "(new)" follows them.
    problems = {h["id"]: (p, h, p.read_text(encoding="utf-8")) for p, h in pages("problem")}
    for p, h in rounds:
        if h.get("status") in ("planned", "running"):
            body = p.read_text(encoding="utf-8")
            part = body[body.find("## Problems touched"):].split(NL + "## ")[0] if "## Problems touched" in body else ""
            for i in sorted(set(re.findall(r"\|([A-Z]\d+)\]\]", part))):
                if i in problems and problems[i][1].get("status") in ("found", "open", "in-progress") and NL + "## Plan" + NL not in problems[i][2]:
                    warn.append(f"{h['id']} works on {i}, which has no Plan section (wiki/AGENTS.md, \"A plan before the work\")")
    for i, (p, h, text) in problems.items():
        if h.get("status") in ("done", "dropped") or NL + "## Plan" + NL not in text:
            continue
        plan = text[text.index(NL + "## Plan" + NL) + 9:].split(NL + "## ")[0]
        fresh = set(re.findall(r"`([^`\s]+)` \(new", plan))
        for f in sorted(set(re.findall(r"`((?:sim|tools|node|data|docs|sources)/[^`\s*]+)`", plan)) - fresh):
            if not (REPO / f).exists() and not any(f.startswith(n.rstrip("/") + "/") for n in fresh):
                warn.append(f"{p.name}: its Plan names {f}, which is not there; correct it, or mark it (new)")
    # The two work orders (plan/work-order.md has the rules): software an agent can close, hardware for the owner's
    # hands. The software list's Ready section may hold only software that waits for nothing.
    plan_dir = BASE / "plan"

    def ids_in(text):
        return set(re.findall(r"\|([A-Z]\d+)\]\]", text))

    def read(name):
        q = plan_dir / name
        return q.read_text(encoding="utf-8") if q.exists() else ""

    soft, hard = read("work-order-software.md"), read("work-order-hardware.md")
    cut = soft.find("## Found while iterating")
    if cut < 0:
        cut = soft.find("## Waiting for the owner")
    ready_ids = ids_in(soft[soft.find("## Ready"):cut if cut >= 0 else len(soft)]) if "## Ready" in soft else set()
    fcut, wcut = soft.find("## Found while iterating"), soft.find("## Waiting for the owner")
    found_ids = ids_in(soft[fcut:wcut if wcut > fcut else len(soft)]) if fcut >= 0 else set()
    cut = wcut
    waiting_ids = ids_in(soft[cut:]) if cut >= 0 else set()
    hard_ids = ids_in(hard)
    for p, h in pages("problem"):
        i, live = h["id"], h.get("status") in ("found", "open", "in-progress", "waiting")
        if h.get("status") == "found":
            if i not in found_ids:
                warn.append(f"{i} was found while iterating but is not in the software work order's 'Found while iterating' section")
            continue
        if i in found_ids:
            warn.append(f"{i} is in 'Found while iterating' but its status is {h.get('status')}: it was evaluated, move it to its section")
        if h.get("track") not in ("software", "hardware"):
            warn.append(f"{i}: no track; set track=software (an agent can close it) or track=hardware (the owner's hands)")
            continue
        if i in ready_ids and not is_ready(h):
            why = ("it is hardware" if h.get("track") == "hardware" else f"it waits for {h.get('blocked_by')}" if h.get("blocked_by")
                   else f"its status is {h.get('status')}")
            warn.append(f"{i} is in the software work order's Ready section but {why}: an agent's plan would stop on it")
        if is_ready(h) and i not in ready_ids:
            warn.append(f"{i} is software and ready but not in the software work order's Ready section")
        if live and h.get("track") == "software" and not is_ready(h) and i not in waiting_ids and i not in ready_ids:
            warn.append(f"{i} is software waiting for {h.get('blocked_by') or 'something not named'} but is in neither waiting section of the software work order")
        if live and h.get("track") == "hardware" and i not in hard_ids:
            warn.append(f"{i} is hardware but not on the hardware work order")
        if live and h.get("track") == "software" and h.get("status") == "waiting" and not h.get("blocked_by"):
            warn.append(f"{i} is waiting but does not say for what (blocked_by)")
        if not live and (i in ready_ids or i in waiting_ids):
            warn.append(f"{i} is {h.get('status')} but still on the software work order")
    # A candidate taken into a data version gets a verdict once that version is scored (wiki/AGENTS.md, "C or D"): its
    # header names the versions (taken_into: "3.5, 3.6") and those it has a verdict for (verdict_for); a version counts as
    # scored when its plan page (plan/data-version-3-6.md) has a "scored" date in its header.
    for p, h in pages("problem"):
        if not re.match(r"C\d", h["id"]) or not h.get("taken_into"):
            continue
        given = set(re.findall(r"\d+(?:\.\d+)+", h.get("verdict_for", "")))
        for v in re.findall(r"\d+(?:\.\d+)+", h["taken_into"]):
            q = plan_dir / f"data-version-{v.replace('.', '-')}.md"
            hv = read_head(q)[0] if q.exists() else {}
            if hv.get("scored") and v not in given:
                warn.append(f"{h['id']} went into data version {v}, scored {hv['scored']}, but has no verdict for it: done, kept "
                            f"(with what next) or dropped, the result in History, then set {h['id']} verdict_for=...")
    for q in plan_dir.glob("*.md"):
        hq, _ = read_head(q)
        if hq.get("status") == "superseded" and not hq.get("superseded_by"):
            warn.append(f"{q.name}: superseded without superseded_by")
    # the long files must not grow again
    sizes = json.loads(SIZES.read_text(encoding="utf-8")) if SIZES.exists() else {}
    now_sizes = {f: (REPO / f).read_text(encoding="utf-8").count(NL) for f in LONG_FILES if (REPO / f).exists()}
    for f, n in now_sizes.items():
        if f in sizes and n > sizes[f] + GROW_MAX_LINES and not accept:
            warn.append(f"{f} grew from {sizes[f]} to {n} lines: results belong in a round, finding or problem page, not there "
                        "(if the edit was a deliberate how-to or stage change: health --accept)")
    if accept or not SIZES.exists():
        SIZES.parent.mkdir(exist_ok=True)
        SIZES.write_text(json.dumps(now_sizes, indent=1) + NL, encoding="utf-8", newline=NL)
        print("long-file sizes recorded")
    for w in warn:
        print("WARN  " + w)
    counts = {}
    for _p, h in pages("problem"):
        counts[h.get("status", "?")] = counts.get(h.get("status", "?"), 0) + 1
    last = rounds[-1][1] if rounds else {}
    print(f"problems: " + ", ".join(f"{v} {k}" for k, v in sorted(counts.items())) + f"; latest round {last.get('id', '-')} ({last.get('status', '-')})")
    print("healthy" if not faults and not warn else f"{len(warn)} warning(s)" + (", faults above" if faults else ""))
    return faults


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list")
    s.add_argument("--node")
    s.add_argument("--status")
    s.add_argument("--area")
    s.add_argument("--track", choices=("software", "hardware"))
    s.add_argument("--ready", action="store_true", help="software problems an agent can work now: not finished, not blocked")
    s = sub.add_parser("path")
    s.add_argument("id")
    s = sub.add_parser("new")
    s.add_argument("node", choices=("problem", "round", "finding"))
    s.add_argument("args", nargs="+")
    s.add_argument("--area")
    s.add_argument("--lane", default="")
    s.add_argument("--kind", default="logic")
    s.add_argument("--who", choices=("software", "hardware"), help="new problem: who can close it (default by its letter)")
    s.add_argument("--blocked-by", default="", help="new problem: what it waits for (an id, or the owner's yes)")
    s.add_argument("--found-in", default="", help="new problem found while iterating: the round or chain it came up in "
                   "(status found; it goes in the software work order's 'Found while iterating' section until evaluated)")
    s = sub.add_parser("set")
    s.add_argument("id")
    s.add_argument("pairs", nargs="+")
    sub.add_parser("index")
    sub.add_parser("check")
    hp = sub.add_parser("health")
    hp.add_argument("--accept", action="store_true")
    a = ap.parse_args()
    if a.cmd == "list":
        for p, h in sorted(pages(a.node), key=lambda ph: (ph[1]["node"], key_of(ph[1]))):
            if a.status and h.get("status") != a.status:
                continue
            if a.area and h.get("area") != a.area:
                continue
            if a.track and h.get("track") != a.track:
                continue
            if a.ready and not is_ready(h):
                continue
            print(f"{h.get('id', ''):>5} | {h.get('status', ''):11} | {short(h.get('title', ''))[:110]} | {p.relative_to(REPO).as_posix()}")
    elif a.cmd == "path":
        print(find(a.id)[0].relative_to(REPO).as_posix())
    elif a.cmd == "new":
        if a.node == "problem":
            if len(a.args) != 2:
                raise SystemExit('new problem ID "title"')
            p = new_problem(a.args[0], a.args[1], a.area, a.lane, track=a.who, blocked_by=a.blocked_by, found_in=a.found_in)
        elif a.node == "round":
            p = new_round(" ".join(a.args), a.kind)
        else:
            p = new_finding(" ".join(a.args))
        build_index()
        print(p.relative_to(REPO).as_posix())
    elif a.cmd == "set":
        p, h = find(a.id)
        changes = dict(pair.split("=", 1) for pair in a.pairs)
        if "status" in changes and changes["status"] not in STATUSES[h["node"]]:
            raise SystemExit(f"status must be one of {', '.join(STATUSES[h['node']])}")
        set_fields(p, changes)
        build_index()
        print(p.relative_to(REPO).as_posix())
    elif a.cmd == "index":
        n = build_index()
        print(f"index pages rebuilt: {n[0]} problems, {n[1]} rounds, {n[2]} findings")
        sys.exit(check())
    elif a.cmd == "check":
        sys.exit(check())
    elif a.cmd == "health":
        sys.exit(health(a.accept))


if __name__ == "__main__":
    main()
