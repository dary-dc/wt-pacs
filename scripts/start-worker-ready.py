#!/usr/bin/env python3
"""Of due.py's rows on stdin, print the names a worker can take now (the procedure's step 4); run in a ledger checkout."""
import re, sys
from datetime import datetime, timezone
from pathlib import Path

LINE = re.compile(r"^(\S+) +(\w+) +([A-Z][A-Z0-9-]+) \| not before (.*?) \| needs (.*?) \| latest (.*)$")
NEED = re.compile(r"\b([A-Z][A-Z0-9]+(?:-[A-Z0-9]+)+) done\b")
NONE = {"", "—", "-"}

def when(cell, now):
    """A `MM-DD HH:MM` cell in the current year; None when unread."""
    try:
        return datetime.strptime(f"{now.year}-{cell[:11]}", "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
    except ValueError:
        return None

def done(row):
    status = Path(f"docs/queue/{row}.md")
    return status.is_file() and re.search(r"^state: *done\b", status.read_text(), re.M | re.I) is not None

def needs_met(cell):
    if cell.strip() in NONE:
        return True
    names = NEED.findall(cell)
    return bool(names) and all(done(n) for n in names)

def fable(tag, row):
    queue = Path(f"docs/queue-{tag}.md")
    return queue.is_file() and re.search(rf"^\| {re.escape(row)} \(Fable\)", queue.read_text(), re.M) is not None

def takeable(line, now):
    m = LINE.match(line)
    if not m:
        return None, "unread"
    tag, state, row, not_before, needs, latest = m.groups()
    if state == "stalled":
        return row, None
    if state != "none":
        return row, state
    if fable(tag, row):
        return row, "Fable, for the backup timer"
    start = when(not_before, now)
    if start is None or start > now:
        return row, "not before " + not_before
    late = when(latest, now)
    if not needs_met(needs) and not (late and late < now):
        return row, "needs " + needs + ("" if NEED.search(needs) else ", naming no row: for the backup timer")
    return row, None

def main():
    now = datetime.strptime(sys.argv[1], "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc) if len(sys.argv) > 1 else datetime.now(timezone.utc)
    rows = []
    for line in filter(str.strip, sys.stdin.read().splitlines()):
        row, why = takeable(line, now)
        if why:
            print(f"left out {row or line[:60]}: {why}", file=sys.stderr)
        else:
            rows.append(row)
    print(" ".join(rows))

if __name__ == "__main__":
    main()
