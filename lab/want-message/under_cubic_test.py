#!/usr/bin/env python3
"""under_cubic.py on set 1's rows (docs/design/evidence/list-under-cubic.md): bytes arrived per byte needed, median by arm,
T 1.075, B 1.068, L 1.000; a fixture that is not a small-frame one has none; no frame was handed to the page twice.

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
claim(under_cubic.bytes_per_byte_needed({**rows[0], "fixture": "dbts_b1"}) is None, "dbts_b1 has a bytes ratio")
claim(sum(map(under_cubic.handed_twice, rows)) == 0, "a frame handed to the page twice in set 1")

for w in wrong:
    print("wrong:", w)
sys.exit(1 if wrong else 0)
