#!/usr/bin/env python3
"""The model's arms side by side: each link and cell's stop by arm (ms, the model's clock), and for today and the spec the
frames that landed between each stop's input and its frame. docs/design/evidence/list-losses-traced.md §4

  python3 lab/want-message/model/arms.py lab/want-message/model/arms.jsonl
"""
import json
import sys
from collections import defaultdict

ARMS = ["T", "L", "L+fifo", "L+waits", "L+shallow", "L+again", "S"]


def ahead(row):
    """Per stop, the frames landed after its input and no later than its frame."""
    out = []
    for i, at, wait in row["waits"]:
        out.append([f for f, t in row["landed"] if at <= t <= at + wait and f != i])
    return out


def main():
    rows = [json.loads(line) for line in open(sys.argv[1])]
    by = defaultdict(dict)
    for r in rows:
        by[(r["link"], r["cell"])][r["arm"]] = r
    print("link cell | " + " | ".join(ARMS) + " | S: ms the buffer was empty with a frame to write and room for it; most unsent at a write, B; frames landed twice")
    for k in sorted(by):
        s = by[k]["S"]
        print(f"{k[0]} {k[1]} | " + " | ".join(f"{by[k][a]['stop']:.0f}" for a in ARMS) + f" | {s['idleMs']}; {s['mostUnsentAtWrite']}; {s['twice']}")
    print("\nframes ahead of each stop (T / S), where they differ")
    for k in sorted(by):
        t, s = ahead(by[k]["T"]), ahead(by[k]["S"])
        if t != s:
            print(f"{k[0]} {k[1]}: " + "; ".join(f"{a} / {b}" for a, b in zip(t, s) if a != b))


if __name__ == "__main__":
    main()
