#!/usr/bin/env python3
"""TCP-WAYS-RUN-REVIEW: the TCP ways' verdicts re-derived from the rows by delivery-prior-art.md §8.1's rule, written blind of h3_read.py."""
import json, random, statistics, sys

READ = {  # reading: (cell, key, field)
    "C0": ("T0", "C0", "ms"), "C1f": ("T1", "C1f", "ms"), "C1x": ("T1", "C1x", "ms"),
    "C2r": ("T2", "C2r", "ms"), "C2r frame 0": ("T2", "C2r", "frame0Ms"),
    "C2a": ("T2", "C2a", "ms"), "C2a5": ("T2", "C2a5", "ms"),
}
FLOOR = {"C0": ["C2r"], "C1f": ["C1f"], "C1x": ["C2r"], "C2r": ["C2r"], "C2r frame 0": ["C2r frame 0"],
         "C2a": ["C2r"], "C2a5": ["C2r", "C2a"]}

def rows(path):
    out, rcv = {}, {}
    for line in open(path):
        if line.startswith('h3 {"round"'):
            d = json.loads(line[3:])
            out[(d["round"], d["cell"], d["arm"])] = d
            rcv[d["rcvbufErrors"]] = rcv.get(d["rcvbufErrors"], 0) + 1
    return out, rcv

def ratios(rs, reading, arm):
    cell, key, field = READ[reading]
    rounds = sorted({r for r, c, a in rs if c == cell and r > 0})  # round 0 is the warm-up
    return [rs[(r, cell, arm)][key][field] / rs[(r, cell, "W")][key][field] - 1
            for r in rounds if (r, cell, arm) in rs and (r, cell, "W") in rs]

def boot(x, n=10000, seed=1):
    rng = random.Random(seed)
    meds = sorted(statistics.median(rng.choices(x, k=len(x))) for _ in range(n))
    return statistics.median(x), meds[int(0.025 * n)], meds[int(0.975 * n) - 1]

def verdict(lo, hi, m):
    if hi < -m: return "better"
    if lo > m: return "worse"
    if -m <= lo and hi <= m: return "tie"
    return "not decided"

for path in sys.argv[1:]:
    rs, rcv = rows(path)
    print(f"== {path}  rcvbufErrors per check: {rcv}")
    floors = {}
    for reading in READ:
        if READ[reading][0] == "T0": continue
        _, lo, hi = boot(ratios(rs, reading, "WW"))
        floors[reading] = max(abs(lo), abs(hi))
    for reading in READ:
        m = max([0.02] + [floors[f] for f in FLOOR[reading]])
        for arm in ("WS", "H2"):
            x = ratios(rs, reading, arm)
            med, lo, hi = boot(x)
            print(f"{reading:12} {arm:3} n={len(x):2} median {med*100:+6.1f} % [{lo*100:+6.1f}, {hi*100:+6.1f}]  m {m*100:4.1f} %  {verdict(lo, hi, m)}")
        if reading != "C0":
            med, lo, hi = boot(ratios(rs, reading, "WW"))
            print(f"{reading:12} WW  A/A median {med*100:+6.1f} % [{lo*100:+6.1f}, {hi*100:+6.1f}]")
