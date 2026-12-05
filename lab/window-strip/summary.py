#!/usr/bin/env python3
"""lab/window-strip/summary.py ROWS.tsv: per mode and measure, each arm's median, and the median of the per-round
differences against A (and S against B, the strip alone) with a 95 % bootstrap interval; A2 - A is the noise floor. docs/lines/client.md, *The window strip*"""
import random
import statistics
import sys
from collections import defaultdict

MEASURES = ("first picture", "fill", "missing", "painted")
rows = defaultdict(dict)
void = 0
for line in open(sys.argv[1]):
    arm, rnd, mode, *cells = line.rstrip("\n").split("\t")
    if cells[0] == "VOID":
        void += 1
        continue
    rows[mode, int(rnd)][arm] = [None if c in ("NA", "None", "null", "undefined") else float(c) for c in cells]

random.seed(1)


def interval(d):
    meds = sorted(statistics.median(random.choices(d, k=len(d))) for _ in range(2000))
    return meds[50], meds[1949]


print(f"void runs: {void}")
for mode in sorted({m for m, _ in rows}):
    rounds = [r for (m, _), r in rows.items() if m == mode]
    for k, name in enumerate(MEASURES):
        if any(r.get("A", [None] * 4)[k] is None for r in rounds):
            continue
        meds = {a: statistics.median(r[a][k] for r in rounds if a in r) for a in ("A", "A2", "B", "S")}
        print(f"{mode} {name}: medians " + ", ".join(f"{a} {m:.1f}" for a, m in meds.items()) + f" ms ({len(rounds)} rounds)")
        for a, base in (("A2", "A"), ("B", "A"), ("S", "A"), ("S", "B")):
            d = [r[a][k] - r[base][k] for r in rounds if a in r and base in r]
            lo, hi = interval(d)
            print(f"  {a} - {base}: median {statistics.median(d):+.1f} ms [{lo:+.1f}, {hi:+.1f}]")
