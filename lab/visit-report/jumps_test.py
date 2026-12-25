#!/usr/bin/env python3
"""jumps.py on synthetic kept lines: a step's where is counted held, not held in the opening fill or after it; a jump is a step
of more than one frame from the step before; a step not told is not counted; the visit's last report gives the steps; an older
schema is skipped; the summary gives the share not held and the median wait of those painted.

usage: jumps_test.py   — exits 1 naming each wrong claim"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jumps  # noqa: E402


def kept(visit, sent, steps, schema=7):
    report = {"schema": schema, "visit": visit, "sent": sent, "openMs": 9000, "series": {"frames": 50, "fillFrames": 15}, "steps": steps}
    return json.dumps({"at": "2026-12-25T12:00:00Z", "report": json.dumps(report)})


STEPS = [[100, 0, 3, 0], [200, 1, 4, 0], [300, 30, 900, 1], [400, 31, None, 2], [500, 10, 700, 2], [600, 11, 5, None]]
LINES = [
    kept("a", 0, STEPS[:2]),
    kept("a", 1, STEPS),
    kept("old", 0, [[100, 0, 3]], schema=6),
]

wrong = []


def claim(ok, what):
    if not ok:
        wrong.append(what)


c = jumps.counts(STEPS)
claim(c["step"][:3] == [5, 1, 2], f"steps told 5, 1 not held in the fill, 2 after: {c['step']}")
claim(c["jump"][:3] == [2, 1, 1], f"jumps 0→30 (in the fill) and 31→10 (after): {c['jump']}")
claim(c["step"][3] == [900, None, 700], f"the unheld steps' waits: {c['step'][3]}")

out = subprocess.run([sys.executable, str(Path(__file__).with_name("jumps.py")), "/dev/stdin"], input="\n".join(LINES),
                     capture_output=True, text=True, check=True)
rows = out.stdout.splitlines()
claim(rows[1:] == ["a\t50\t15\t5\t1\t2\t2\t1\t1\t900,-,700"], f"one row, the visit's last report: {out.stdout!r}")
claim("# steps told 5: not held 60.0% (1 in the opening fill, 2 after); unheld wait median 800 ms of 2 painted; 1 visits" in out.stderr,
      f"the summary: {out.stderr!r}")
claim("# jumps told 2: not held 100.0%" in out.stderr, f"the jumps' summary: {out.stderr!r}")

for w in wrong:
    print(f"wrong: {w}")
sys.exit(1 if wrong else 0)
