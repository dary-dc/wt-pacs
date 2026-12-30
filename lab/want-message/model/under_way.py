#!/usr/bin/env python3
"""The limits on what is under way, by condition, frame size, link and cell: each arm's stop (ms, the model's clock), the
link's idle time above the cell's least, and the bytes under way at the last step. docs/design/evidence/list-under-way-limit.md §4

  python3 lab/want-message/model/under_way.py lab/want-message/model/under-way.jsonl [--cells]
"""
import json
import sys
from collections import defaultdict

ARMS = ["T", "S", "S+4f", "S+1MB", "S+w2MB", "S+rate"]
# Run after the predictions, read against the six: docs/design/evidence/list-under-way-limit.md §4
LATER = ["S+w4MB"]
RATE = {"r40": 2500, "r150": 2500, "c725": 12875, "c725q": 12875}


def size(r):
    return "2.1M" if r["frame"] is None else f"{r['frame'] / 1e6:g}M"


def main():
    rows = [json.loads(line) for line in open(sys.argv[1])]
    by = defaultdict(dict)
    for r in rows:
        by[(r["cond"], size(r), r["link"], r["cell"])][r["arm"]] = r
    behind, idle, stuck = defaultdict(list), defaultdict(list), defaultdict(int)
    for (cond, sz, link, cell), a in sorted(by.items()):
        frame_ms = (50_000 if cell == "SMALL" else float(sz[:-1]) * 1e6) / RATE[link]
        least = min(a[x]["linkIdleMs"] for x in ARMS)
        for x in ARMS + [x for x in LATER if x in a]:
            r = a[x]
            if r["stuck"] is not None:
                stuck[x] += 1
            elif x != "T" and a["T"]["stuck"] is None and r["stop"] > a["T"]["stop"] + max(0.05 * a["T"]["stop"], frame_ms):
                behind[x].append(f"{cond} {sz} {link} {cell} {r['stop'] - a['T']['stop']:+.0f}")
            if r["linkIdleMs"] - least > 50:
                idle[x].append(f"{cond} {sz} {link} {cell} {r['linkIdleMs'] - least}")
        if "--cells" in sys.argv:
            stop = lambda r: "stuck" if r["stuck"] is not None else f"{r['stop']:.0f}"
            print(f"{cond} {sz} {link} {cell} | " + " | ".join(stop(a[x]) for x in ARMS)
                  + " | idle+ " + ", ".join(str(a[x]["linkIdleMs"] - least) for x in ARMS)
                  + " | MB under way " + ", ".join(f"{(a[x]['underWayAtStop'] or 0) / 1e6:.1f}" for x in ARMS))
    print(f"visits {len(rows)}, cells {len(by)}; arms {', '.join(ARMS)}")
    for x in ARMS + [x for x in LATER if behind[x] or idle[x] or x in {r["arm"] for r in rows}]:
        print(f"{x}: behind today in {len(behind[x])} cells, the link idle over the cell's least by > 50 ms in {len(idle[x])}, stuck {stuck[x]}")
    for name, d in (("behind", behind), ("idle", idle)):
        for x in ARMS + LATER:
            if d[x]:
                print(f"  {name} {x}: " + "; ".join(d[x]))


if __name__ == "__main__":
    main()
