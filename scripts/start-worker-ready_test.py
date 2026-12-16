#!/usr/bin/env python3
"""Claims of start-worker-ready.py: it fires only rows whose not-before has passed and whose needs are met."""
import subprocess, sys, tempfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "start-worker-ready.py"
NOW = "2026-12-16 02:00"
QUEUE = """\
| row | not before | needs | output | latest |
| --- | --- | --- | --- | --- |
| SLOW (Fable) | 12-16 01:00 | — | x | 12-18 12:00 |
"""
STATUS = {"BUILD-DONE": "state: done\n", "BUILD-RUNNING": "state: started\nheartbeat: 2026-12-16T01:50Z\n"}

def line(row, not_before="12-16 01:00", needs="—", latest="12-18 12:00", state="none"):
    return f"usage-2026-12-16 {state:8} {row} | not before {not_before} | needs {needs} | latest {latest}"

CASES = {
    "a row due, needing nothing, is fired": (line("FREE"), "FREE"),
    "a row whose not-before is 30 minutes ahead is left out": (line("EARLY", not_before="12-16 02:30"), ""),
    "a row whose not-before has just passed is fired": (line("ONTIME", not_before="12-16 02:00"), "ONTIME"),
    "a row whose need is done is fired": (line("REVIEW-A", needs="BUILD-DONE done"), "REVIEW-A"),
    "a row whose need is running is left out": (line("REVIEW-B", needs="BUILD-RUNNING done"), ""),
    "a row whose need has no status file is left out": (line("REVIEW-C", needs="BUILD-NEW done"), ""),
    "a row with alternative needs is left out unless every row named is done": (line("EITHER", needs="BUILD-DONE done or BUILD-NEW done"), ""),
    "a row with alternative needs, every row named done, is fired": (line("BOTH", needs="BUILD-DONE done or the owner's word"), "BOTH"),
    "a row with needs it cannot read is left out": (line("PROSE", needs="the owner's word"), ""),
    "a row past its latest is fired without its needs": (line("LATE", needs="BUILD-NEW done", latest="12-16 01:30"), "LATE"),
    "a stalled row is fired whatever its cells": (line("STUCK", not_before="12-17 00:00", needs="BUILD-NEW done", state="stalled"), "STUCK"),
    "a running row is left out": (line("BUSY", state="running"), ""),
    "a row marked (Fable) is left for the backup timer": (line("SLOW"), ""),
    "a line it cannot read is left out": ("check    docs/lines/coordination.md §Queue files: ...", ""),
}

def main():
    fails = 0
    with tempfile.TemporaryDirectory() as ledger:
        (Path(ledger) / "docs/queue").mkdir(parents=True)
        (Path(ledger) / "docs/queue-usage-2026-12-16.md").write_text(QUEUE)
        for row, text in STATUS.items():
            (Path(ledger) / f"docs/queue/{row}.md").write_text(text)
        for claim, (stdin, want) in CASES.items():
            got = subprocess.run([sys.executable, "-I", str(SCRIPT), NOW], input=stdin, capture_output=True, text=True, cwd=ledger).stdout.strip()
            ok = got == want
            print(("ok   " if ok else "FAIL ") + claim + ("" if ok else f": got '{got}', want '{want}'"))
            fails += not ok
        whole = "\n".join(stdin for stdin, _ in CASES.values())
        got = subprocess.run([sys.executable, "-I", str(SCRIPT), NOW], input=whole, capture_output=True, text=True, cwd=ledger).stdout.strip()
        want = " ".join(w for _, w in CASES.values() if w)
        print(("ok   " if got == want else "FAIL ") + f"all at once, in order: '{got}'")
        fails += got != want
    sys.exit(1 if fails else 0)

if __name__ == "__main__":
    main()
