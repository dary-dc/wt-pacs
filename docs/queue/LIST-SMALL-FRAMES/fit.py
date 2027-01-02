"""SMALL's jump against the frames that landed ahead of it, each visit: jump − ahead × F ÷ R, by link.

python3 -I fit.py ROWS.jsonl [...]
"""
import json
import statistics
import sys
from collections import defaultdict

from rows import visit

FRAME_MS = {"r40": 20.0, "r150": 20.0, "c725": 50_000 / 12_875, "c55": 50_000 / 12_875, "f20": 4.0}
rest = defaultdict(list)
for p in sys.argv[1:]:
    for line in open(p):
        r = json.loads(line)
        if r.get("cell") != "SMALL" or r.get("void") or r["link"] not in FRAME_MS:
            continue
        v = visit(r)
        rest[(r["link"], r["arm"] in ("T", "TS", "T-cubic"))].append(v["jump"] - v["ahead"] * FRAME_MS[r["link"]])
for (link, today), xs in sorted(rest.items()):
    q = statistics.quantiles(xs, n=4)
    print(f"{link} {'today' if today else 'list '} n={len(xs)} jump - ahead*F/R: median {statistics.median(xs):.0f} ms, quartiles {q[0]:.0f}..{q[2]:.0f}")
