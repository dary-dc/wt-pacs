#!/usr/bin/env python3
"""pauses.py on synthetic kept lines: a pause over the bound counts once, as in front or with a hide inside; the fill's
report is no hide though every later report carries its fillMs too, and a hide at the pause's start is inside it; a gap at the bound is no pause; the visit's last report
gives the steps and the summary its rate per open hour; a foreign line or an older schema is skipped.

usage: pauses_test.py   — exits 1 naming each wrong claim"""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pauses  # noqa: E402


def kept(visit, sent, open_ms, steps, fill_ms=None):
    report = {"schema": 5, "visit": visit, "sent": sent, "openMs": open_ms, "fillMs": fill_ms, "steps": steps, "stepsLeftOut": 0}
    return json.dumps({"at": "2026-12-24T12:00:00Z", "report": json.dumps(report)})


STEPS = [[1000, 0, 5], [2000, 1, 4], [40000, 2, 180], [41000, 3, 3], [120000, 4, 900], [150000, 5, 2]]
LINES = [
    "not json",
    json.dumps({"at": "x", "report": json.dumps({"schema": 3, "visit": "old", "sent": 0, "openMs": 1, "steps": []})}),
    kept("a", 0, 30000, STEPS[:2], fill_ms=9000),
    kept("a", 2, 200000, STEPS, fill_ms=9000),
    kept("a", 1, 100000, STEPS[:4], fill_ms=9000),
    kept("b", 0, 1000, [[1000, 0, 5]]),
    kept("b", 1, 90000, [[1000, 0, 5], [60000, 1, 7]]),
]

wrong = []


def claim(ok, what):
    if not ok:
        wrong.append(what)


by_visit = pauses.visits(LINES)
claim(sorted(by_visit) == ["a", "b"], "a foreign line or an older schema was read as a visit")
found = pauses.pauses(by_visit["a"], 30000)
claim(len(found) == 2, f"two pauses over 30 s expected, got {found}")
claim(found[0] == (2000, 38000, False, 180), f"the 38 s pause is in front, its next wait 180 ms: {found[:1]}")
claim(found[1] == (41000, 79000, True, 900), f"the 79 s pause holds the hide at 100 s: {found[1:]}")
claim(pauses.pauses(by_visit["b"], 30000)[0][2], "a hide at the pause's first step was not inside it")
claim(pauses.hides(by_visit["a"]) == [100000, 200000], "the fill's report was counted as a hide")
claim(pauses.pauses(by_visit["a"], 38000) == [found[1]], "a gap equal to the bound was counted as a pause")
seven = pauses.visits([json.dumps({"at": "x", "report": json.dumps({"schema": 7, "visit": "c", "sent": 0, "openMs": 50000,
                                                                    "steps": [[1000, 0, 5, 0], [40000, 1, 7, 2]]})})])
claim(pauses.pauses(seven["c"], 30000) == [(1000, 39000, False, 7)], "steps of four, schema 7, were not read")

out = subprocess.run([sys.executable, str(Path(__file__).with_name("pauses.py")), "/dev/stdin"], input="\n".join(LINES),
                     capture_output=True, text=True, check=True)
claim(out.stdout.splitlines()[1] == "a\t200\t6\t0\t1\t38\t1\t180", f"the TSV row: {out.stdout!r}")
claim("1 in front, 2 with a hide inside; 0.08 h open, 12.4 in front per open hour" in out.stderr, f"the summary: {out.stderr!r}")

for w in wrong:
    print(f"wrong: {w}")
sys.exit(1 if wrong else 0)
