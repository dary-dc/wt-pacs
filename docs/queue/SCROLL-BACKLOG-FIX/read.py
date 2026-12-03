"""Reads scroll.mjs's rows: per cell and arm, the median over pairs. python3 read.py rows/*.jsonl"""
import json
import statistics
import sys
from collections import defaultdict

ARMS = ("parent", "child", "child2")
for path in sys.argv[1:]:
    rows = [json.loads(line) for line in open(path)]
    if not rows:
        continue
    print(f"\n## {path.rsplit('/', 1)[-1]}  ({len(rows) // 3} pairs; parent | this | this again, the A/A)")
    by = defaultdict(lambda: defaultdict(list))
    for r in rows:
        for k in ("firstMs", "fillMs", "jumpMs"):
            k in r and by[k][r["arm"]].append(r[k])
        for s in r["scrolls"]:
            for k in ("painted", "decodes", "passed", "longestMs", "lastMs"):
                by[(s["rate"], s["dir"], k)][r["arm"]].append(s[k])
    med = lambda key: " | ".join(f"{statistics.median(by[key][a]):.0f}" for a in ARMS)
    for k in (k for k in ("firstMs", "fillMs", "jumpMs") if by[k]):
        print(f"{k:>24}: {med(k)}")
    for key in sorted(k for k in by if isinstance(k, tuple)):
        rate, d, k = key
        print(f"{rate:>5}/s {'forward' if d == 'f' else 'back':>7} {k:>9}: {med(key)}")
