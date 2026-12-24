#!/usr/bin/env python3
"""List the queue rows a worker could take at a ledger revision (--all: every row not done); exit 1 when anything could not be read."""
import re, subprocess, sys
from datetime import datetime, timezone
ALL = "--all" in sys.argv
sys.argv = [a for a in sys.argv if a != "--all"]
rev = sys.argv[1] if len(sys.argv) > 1 else "origin/claude/work-ledger"
now = datetime.strptime(sys.argv[2], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc) if len(sys.argv) > 2 else datetime.now(timezone.utc)
STAMP = r"(\d{4}-\d\d-\d\d)[ T](\d\d:\d\d)"  # both forms in use: `2026-12-09 00:30 UTC` and `2026-12-09T00:30Z`
def show(p):
    r = subprocess.run(["git", "show", f"{rev}:{p}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None
def stamp(day, hm):
    return datetime.strptime(f"{day} {hm}", "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
def state(name):
    s = show(f"docs/queue/{name}.md")
    if s is None:
        return "none"
    st, hb = re.search(r"^state: *(\w+)", s, re.M | re.I), re.search(r"^heartbeat: *" + STAMP, s, re.M)
    if not st:
        raise ValueError("no state line")
    if st.group(1).lower() != "started":
        return st.group(1).lower()
    if not hb:
        return "stalled"  # a heartbeat it cannot read lists the row, never drops it
    return "stalled" if (now - stamp(*hb.groups())).total_seconds() >= 3600 else "running"
def waits(cells, states):
    """True only when the row surely cannot be taken now; anything unread keeps the row listed."""
    try:
        if (stamp(f"{now.year}-{cells[0][:5]}", cells[0][6:11]) - now).total_seconds() > 1800:  # due within 30 min stays listed
            return True
    except ValueError:
        pass
    if " or " in cells[1]:
        return False  # alternatives: not read here
    return any(states(n) not in ("done", "check") for n in re.findall(r"\b([A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+) done\b", cells[1]))
out, failed = [], False
try:
    listing = show("docs/lines/coordination.md").split("## Queue files")[1].split("\n## ")[0]
    PATH = r"docs/queue-[\w.-]+?\.md"
    items = "\n".join(re.findall(r"^[ \t]*(?:[-*+]|\d+[.)])[ \t].*$", listing, re.M))  # list items, any marker or indent; prose is not a listing
    queues = [(m.group(1), stamp(m.group(2), m.group(3))) for m in re.finditer(f"({PATH})[^\n]*?\\bcloses " + STAMP, items)]
    unread = set(re.findall(PATH, items)) - {q for q, _ in queues}
    if unread:
        raise ValueError(f"no closing time read for {sorted(unread)}")  # never skip a listed file
    assert queues, "no queue file listed"
except Exception as e:
    print(f"check    docs/lines/coordination.md §Queue files: {e!r}")
    sys.exit(1)
for q, closes in queues:
    if now > closes:
        continue
    try:
        rows = show(q).split("\n## Rows")[1].split("\n## ")[0]
    except Exception as e:
        out.append(f"{q[11:-3]} check    {q}: {e!r}"); failed = True; continue
    for line in rows.splitlines():
        m = re.match(r"\| ([A-Z][A-Z0-9-]+)(.*?)\|", line)
        if not m or m.group(1) == "row" or re.search(r"\*\*(held|local)\b|the owner's\)", m.group(2)):
            continue
        try:
            s = state(m.group(1))
        except Exception:
            s, failed = "check", True
        cells = [c.strip() for c in line.split("|")[2:6]]
        def states(n):
            try:
                return state(n)
            except Exception:
                return "check"
        if s in ("none", "stalled", "running", "check") and (ALL or not (s == "running" or (s == "none" and waits(cells, states)))):
            out.append(f"{q[11:-3]} {s:8} {m.group(1)} | not before {cells[0]} | needs {cells[1][:160]} | latest {cells[3]}")
print("\n".join(out))
sys.exit(1 if failed else 0)
