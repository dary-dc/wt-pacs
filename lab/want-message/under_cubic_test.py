#!/usr/bin/env python3
"""under_cubic.py on set 1's rows (docs/design/evidence/list-under-cubic.md): bytes arrived per byte needed, median by arm,
T 1.075, B 1.068, L 1.000; no frame was handed to the page twice. On set 4's first c725 TURN-CLOCK row (round 0, T):
frames 7-19 asked again after leaving the memory window and not answered are not handed twice, and its bytes per byte needed
is over the 35 distinct frames landed, 1.000.

usage: under_cubic_test.py   — exits 1 naming each wrong claim"""
import json
import statistics
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import under_cubic  # noqa: E402

rows = [json.loads(line) for line in open(HERE / "rows" / "under-cubic-small.jsonl")]
wrong = []


def claim(ok, what):
    if not ok:
        wrong.append(what)


for arm, want in (("T", 1.075), ("B", 1.068), ("L", 1.000)):
    got = statistics.median(under_cubic.bytes_per_byte_needed(r) for r in rows if r["arm"] == arm)
    claim(round(got, 3) == want, f"{arm}: bytes per byte needed {got:.4f}, not {want}")
claim(sum(map(under_cubic.handed_twice, rows)) == 0, "a frame handed to the page twice in set 1")
turn = next(r for r in map(json.loads, open(HERE / "rows" / "fixed-tip-gestures.jsonl"))
            if (r["round"], r["link"], r["cell"], r["arm"]) == (0, "c725", "TURN-CLOCK", "T"))
claim(len(turn["landed"]) == 48, "the TURN-CLOCK row no longer holds its 13 unanswered asks")
claim(under_cubic.handed_twice(turn) == 0, "an unanswered ask counted as a frame handed twice")
claim(round(under_cubic.bytes_per_byte_needed(turn), 3) == 1.000, "TURN-CLOCK's bytes not over its frames landed")

for w in wrong:
    print("wrong:", w)
sys.exit(1 if wrong else 0)
