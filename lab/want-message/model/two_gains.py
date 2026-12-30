#!/usr/bin/env python3
"""The two gains apart: each link and cell's stop by arm (ms, the model's clock), frames landed twice, ms the link sat idle
with a frame to write. docs/design/evidence/list-two-gains.md §4

  python3 lab/want-message/model/two_gains.py lab/want-message/model/two-gains.jsonl
"""
import json
import sys
from collections import defaultdict


def main():
    rows = [json.loads(line) for line in open(sys.argv[1])]
    arms = list(dict.fromkeys(r["arm"] for r in rows))
    by = defaultdict(dict)
    for r in rows:
        by[(r["link"], r["cell"])][r["arm"]] = r
    print("link cell | stop: " + " | ".join(arms) + " | twice: " + ", ".join(arms) + " | idle ms: " + ", ".join(arms))
    for k in sorted(by):
        a = by[k]
        stop = lambda r: "stuck" if r["stuck"] is not None else f"{r['stop']:.0f}"
        print(f"{k[0]} {k[1]} | " + " | ".join(stop(a[x]) for x in arms)
              + " | " + ", ".join(str(a[x]["twice"]) for x in arms)
              + " | " + ", ".join(str(a[x]["idleMs"]) for x in arms))


if __name__ == "__main__":
    main()
