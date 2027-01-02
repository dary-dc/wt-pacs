#!/usr/bin/env python3
"""Frames landed during each step's wait other than the wanted one, the median by link, cell, step and arm.
docs/transport/evidence/lists-only-under-cubic.md §5.

    python3 lab/want-message/ahead.py ROWS.jsonl
"""
import json
import statistics as st
import sys
from collections import defaultdict


def ahead(row):
    """For each step shown, the frames other than the one it wanted whose last byte landed while it waited."""
    out = []
    for k, (wait, t0) in enumerate(zip(row["steps"], row["stepAt"])):
        step = row["gestures"][k]
        want = step[-1] if isinstance(step, list) else step
        out.append(sum(1 for f in row["landed"] if f.get("lastByte") and t0 <= f["lastByte"] <= t0 + wait and f["i"] != want))
    return out


def main():
    by = defaultdict(lambda: defaultdict(list))
    for line in open(sys.argv[1]):
        row = json.loads(line)
        if row.get("void") or row.get("error") or row["cell"] == "SMALL":
            continue
        for k, n in enumerate(ahead(row)):
            by[(row["link"], row["cell"], k)][row["arm"]].append(n)
    for (link, cell, k), arms in sorted(by.items()):
        if any(n for v in arms.values() for n in v):
            print(f"{link:5} {cell:7} step{k}  " + "  ".join(f"{a} {st.median(v):g}" for a, v in sorted(arms.items())))


if __name__ == "__main__":
    main()
