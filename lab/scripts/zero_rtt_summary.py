#!/usr/bin/env python3
"""zero_rtt_cells.sh's rows as round trips: median (min–max) to the first and the last byte per arm, cell and frame.

usage: zero_rtt_summary.py ROWS.jsonl
"""
import json
import statistics
import sys
from collections import defaultdict

ARMS = ["base", "tickets", "early", "all", "tokens"]
CELLS = ["new", "used", "crowded"]
rows = [json.loads(line) for line in open(sys.argv[1])]
failed = [r for r in rows if "failed" in r]
cells = defaultdict(list)
for r in rows:
    if "failed" not in r:
        cells[(r["arm"], r["cell"], r["frame_bytes"])].append(r)
sizes = sorted({k[2] for k in cells})


def spread(values):
    return f"{statistics.median(values):.2f} ({min(values):.2f}–{max(values):.2f})"


print("| arm | cell | " + " | ".join(f"{s} B: first / last" for s in sizes) + " | early data sent, accepted |")
print("| --- | --- | " + " | ".join("---" for _ in sizes) + " | --- |")
for arm in ARMS + sorted({r["arm"] for r in rows} - set(ARMS)):
    for cell in CELLS:
        got = [cells.get((arm, cell, s), []) for s in sizes]
        if not any(got):
            continue
        both = [f"{spread([r['first_rt'] for r in g])} / {spread([r['last_rt'] for r in g])}" if g else "–" for g in got]
        flat = [r for g in got for r in g]
        early = f"{sum(r['early_sent'] for r in flat)}, {sum(r['early_accepted'] is True for r in flat)} of {len(flat)}"
        print(f"| `{arm}` | {cell} | " + " | ".join(both) + f" | {early} |")
print(f"\n{len(rows)} rows, {len(failed)} failed")
