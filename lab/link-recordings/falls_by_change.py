#!/usr/bin/env python3
"""How often a 5G dataset's rate falls or rises 2× or more at a second, by what changed at it: nothing, 5G -> LTE,
LTE -> 5G, or the cell alone. The rule is `rate_log_steps.py --events`': the 2 s mean after a second over the 2 s
before it, both above zero. One line a kind, over every log given.

usage: falls_by_change.py LOG.csv...
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rate_log_steps import seconds


def kind(a, b):
    if a["NetworkMode"] != b["NetworkMode"]:
        return f"{a['NetworkMode']} -> {b['NetworkMode']}"
    return "cell alone" if a["CellID"] != b["CellID"] else "no change"


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    tally = {}
    for path in sys.argv[1:]:
        rows = seconds(path)[0]
        kbit = [int(r["DL_bitrate"]) for r in rows]
        for s in range(2, len(rows) - 1):
            before, after = sum(kbit[s - 2:s]) // 2, sum(kbit[s:s + 2]) // 2
            if before and after:
                n = tally.setdefault(kind(rows[s - 1], rows[s]), [0, 0, 0])
                n[0] += 1
                n[1] += before >= 2 * after
                n[2] += after >= 2 * before
    for k, (n, falls, rises) in sorted(tally.items()):
        print(f"{k}: {n} seconds, falls >= 2x {falls} ({falls / n:.1%}), rises >= 2x {rises} ({rises / n:.1%})")


if __name__ == "__main__":
    main()
