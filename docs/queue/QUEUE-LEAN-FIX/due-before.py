#!/usr/bin/env python3
"""List the queue rows a worker could take at a ledger revision: not done, not blocked, not held/local/owner's."""
import re, subprocess, sys
from datetime import datetime, timezone
rev = sys.argv[1] if len(sys.argv) > 1 else "origin/claude/work-ledger"
now = datetime.strptime(sys.argv[2], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc) if len(sys.argv) > 2 else datetime.now(timezone.utc)
def show(p):
    r = subprocess.run(["git", "show", f"{rev}:{p}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None
coord = show("docs/lines/coordination.md")
qs = re.findall(r"`(docs/queue-\d{4}-\d{2}-\d{2}\.md)`, closes", coord.split("## Queue files")[1].split("\n## ")[0])
out = []
for q in qs:
    t = show(q)
    rows = t[t.index("## Rows"):t.index("## Briefs")]
    for line in rows.splitlines():
        m = re.match(r"\| ([A-Z][A-Z0-9-]+)(.*?)\|", line)
        if not m or m.group(1) in ("row",):
            continue
        name, marks = m.group(1), m.group(2)
        if re.search(r"\*\*(held|local)\b|the owner's\)", marks):
            continue
        s = show(f"docs/queue/{name}.md")
        state = re.search(r"^state: *(\w+)", s, re.M).group(1) if s else "none"
        hb = re.search(r"^heartbeat: *(\d{4}-\d\d-\d\d \d\d:\d\d)", s or "", re.M)
        if state == "started" and hb:
            age = (now - datetime.strptime(hb.group(1), "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)).total_seconds() / 60
            state = "stalled" if age >= 60 else "running"
        if state in ("none", "stalled", "running", "due"):
            cells = [c.strip() for c in line.split("|")[2:6]]
            out.append(f"{q[11:21]} {state:8} {name} | not before {cells[0]} | needs {cells[1][:160]} | latest {cells[3]}")
print("\n".join(out))
