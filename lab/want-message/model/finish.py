#!/usr/bin/env python3
"""Finish, pause and cancel side by side: each link and cell's stop by arm (ms, the model's clock), bytes sent for each
byte needed, the most held written and unacknowledged (MB). docs/design/evidence/list-finish-or-cancel.md §4

  python3 lab/want-message/model/finish.py lab/want-message/model/finish-rows.jsonl
"""
import json
import sys
from collections import defaultdict

ARMS = ["T", "S", "S+pause", "S+cancel", "S+deep", "S+deep+cancel"] + (["S+pause-listed"] if "--recheck" in sys.argv else [])


def main():
    by = defaultdict(dict)
    for r in map(json.loads, open(sys.argv[1])):
        by[(r["link"], r["cell"])][r["arm"]] = r
    print("link cell | stop: " + " | ".join(ARMS) + " | bytes a byte needed: S, pause, cancel | most held MB: S, pause, cancel | cancels")
    for k in sorted(by):
        a = by[k]
        trio = [a[x] for x in ("S", "S+pause", "S+cancel")]
        print(f"{k[0]} {k[1]} | " + " | ".join(f"{a[x]['stop']:.0f}" for x in ARMS)
              + " | " + ", ".join(f"{r['bytesPerByteNeeded']:.3f}" for r in trio)
              + " | " + ", ".join(f"{r['peakHeld'] / 1e6:.2f}" for r in trio)
              + f" | {a['S+cancel']['cancels']}")


if __name__ == "__main__":
    main()
