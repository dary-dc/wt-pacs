#!/usr/bin/env python3
"""tick_windows.busy on synthetic wakes: a ticker on time counts nothing; its time past due counts; a thread blocked 1 s
between a wake and its next sleep counts though no wake is late; a block and a late wake both count; overlapping spans count once; the window clips them.

usage: tick_windows_test.py   — exits 1 naming each wrong claim"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tick_windows import busy, stalled  # noqa: E402

ON_TIME = [(t, 0.0) for t in range(0, 1001, 50)]
LATE = [(0, 0.0), (50, 0.0), (400, 300.0), (450, 0.0)]
BLOCKED = [(0, 0.0), (50, 0.0), (1100, 0.0), (1150, 0.0)]

wrong = []


def claim(what, got, want):
    if abs(got - want) > 1e-9:
        wrong.append(f"{what}: {got}, want {want}")


claim("a ticker on time", busy(ON_TIME, 0, 1000), 0)
claim("a wake 300 ms past due", busy(LATE, 0, 450), 300)
claim("a thread blocked 1 s outside its sleep", busy(BLOCKED, 0, 1150), 1000)
claim("the same block by past due alone", stalled(BLOCKED, 0, 1150)[0], 0)
claim("a 650 ms block then a wake 400 ms past due", busy([(0, 0.0), (1100, 400.0)], 0, 1100), 1050)
claim("spans that overlap (the unix clock stepping back) counted once", busy([(0, 0.0), (100, 0.0), (120, 100.0)], 0, 120), 120)
claim("clipped to the window", busy(BLOCKED, 500, 700), 200)

for w in wrong:
    print(w)
sys.exit(1 if wrong else 0)
