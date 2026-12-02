#!/usr/bin/env python3
"""lab/demo-metrics/summary.py ROWS.tsv: per view, each arm's median fill and first picture (ms), and the median of the
per-round differences against A with a 95 % bootstrap interval; A2 - A is the noise floor. docs/lines/client.md, DEMO-METRICS"""
import random
import statistics
import sys
from collections import defaultdict

rows = defaultdict(dict)
void = 0
for line in open(sys.argv[1]):
    arm, rnd, view, fill, first = line.rstrip("\n").split("\t")
    if fill == "VOID":
        void += 1
        continue
    rows[view, int(rnd)][arm] = (float(fill), float(first))

random.seed(1)


def interval(d):
    meds = sorted(statistics.median(random.choices(d, k=len(d))) for _ in range(2000))
    return meds[50], meds[1949]


print(f"void runs: {void}")
for view in sorted({v for v, _ in rows}):
    rounds = [r for (v, _), r in rows.items() if v == view]
    for k, name in ((0, "fill"), (1, "first picture")):
        meds = {a: statistics.median(r[a][k] for r in rounds if a in r) for a in ("A", "A2", "B", "M")}
        print(f"{view} {name}: medians " + ", ".join(f"{a} {m:.0f}" for a, m in meds.items()) + f" ms ({len(rounds)} rounds)")
        for a in ("A2", "B", "M"):
            d = [r[a][k] - r["A"][k] for r in rounds if a in r and "A" in r]
            lo, hi = interval(d)
            print(f"  {a} - A: median {statistics.median(d):+.0f} ms [{lo:+.0f}, {hi:+.0f}]")
