#!/usr/bin/env python3
"""Drain-round reads binned at the receiver's 10-packet acknowledgement count, and the reads before each let-go by drain size."""
import collections, json, re, sys
LINE = re.compile(r'least_ms=([\d.]+) rate_mbit_s=([\d.e-]+) read_least_ms=([\d.]+) verdict="([\w-]+)"')
MTU, PASS, NEAR, BINS = 1452, 1.25, 1.45, (8, 10, 16, 32, float("inf"))
bins, letgo = collections.defaultdict(lambda: [0, 0, []]), collections.defaultdict(collections.Counter)
for path in sys.argv[1:]:
    for row in map(json.loads, open(path)):
        link = row.get("link") or row["cell"]
        d = [(float(a), float(b), float(c), v) for a, b, c, v in (m.groups() for m in map(LINE.search, row["drain"]) if m)]
        size = lambda x: x[1] * 1e6 / 8 * x[0] / 1000 / MTU
        for i, x in enumerate(d):
            b = next(b for b in BINS if size(x) < b)
            c = bins[(link, b)]; c[0] += 1
            if x[2] > PASS * x[0]:
                c[1] += 1; c[2].append(round(x[2] / x[0], 2))
            if x[3] == "let-go":
                pair = d[i - 1:i + 1]
                near = [p for p in pair if p[2] / p[0] <= NEAR]
                L = letgo[link]; L["let-gos"] += 1
                if near:
                    L["with a near read"] += 1
                    if all(size(p) >= 10 for p in near): L["every near read on >=10"] += 1
                if all(size(p) >= 10 for p in pair): L["both reads on >=10"] += 1
print("link <bin: reads, misses, misses' read/least range")
for (l, b), (n, m, r) in sorted(bins.items()):
    print(f"  {l} <{b}: {n}, {m}" + (f", {min(r)}-{max(r)}" if r else ""))
for l, c in sorted(letgo.items()): print(" ", l, dict(c))
