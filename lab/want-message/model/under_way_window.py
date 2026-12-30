#!/usr/bin/env python3
"""The send window as quinn counts it, by size and acknowledgement delay: each arm's count of cells behind today and of
cells where the link idles over the cell's least, and the pairs §7's predictions name. docs/design/evidence/list-under-way-limit.md §7

  python3 lab/want-message/model/under_way_window.py lab/want-message/model/under-way-window.jsonl [--table]
"""
import json
import sys
from collections import defaultdict

SIZES = ["0.5", "0.75", "1", "2", "4"]
ARMS = ["T", "S", "S+4f", "S+1MB", "S+rate"] + [f"S+{k}{mb}MB" for k in "wqp" for mb in SIZES]
RATE = {"r40": 2500, "r150": 2500, "c725": 12875, "c725q": 12875}
GESTURES = {"BURST", "FLICK", "JUMPS", "NORMAL", "OPEN-SCROLL", "RUN", "TURN-CLOCK"}


def size(r):
    return "2.1M" if r["frame"] is None else f"{r['frame'] / 1e6:g}M"


def stop(r):
    return "stuck" if r["stuck"] is not None else f"{r['stop']:.0f}"


def main():
    rows = [json.loads(line) for line in open(sys.argv[1])]
    by = defaultdict(dict)
    for r in rows:
        by[(r["ackDelay"], r["cond"], size(r), r["link"], r["cell"])][r["arm"]] = r
    behind, idle, stuck, total = defaultdict(list), defaultdict(list), defaultdict(int), defaultdict(int)
    off_w = defaultdict(list)
    for key, a in sorted(by.items()):
        ad, cond, sz, link, cell = key
        frame_ms = (50_000 if cell == "SMALL" else float(sz[:-1]) * 1e6) / RATE[link]
        least = min(a[x]["linkIdleMs"] for x in ARMS)
        for x in ARMS:
            r = a[x]
            total[(x, ad)] += r["stop"] if r["stuck"] is None else 0
            if r["stuck"] is not None:
                stuck[(x, ad)] += 1
            elif x != "T" and a["T"]["stuck"] is None and r["stop"] > a["T"]["stop"] + max(0.05 * a["T"]["stop"], frame_ms):
                behind[(x, ad)].append(key)
            if r["linkIdleMs"] - least > 50:
                idle[(x, ad)].append(key)
        for k in "qp":
            for mb in SIZES:
                w, x = a[f"S+w{mb}MB"], a[f"S+{k}{mb}MB"]
                if x["linkIdleMs"] - w["linkIdleMs"] > 50 or x["stop"] > 1.05 * w["stop"] + 50 or x["stuck"] != w["stuck"]:
                    off_w[(f"S+{k}{mb}MB", ad)].append(key)
    print(f"visits {len(rows)}, cells {len(by)}; behind = stop over T's by > 5 % or a frame's time; idle = link idle over the cell's least by > 50 ms;"
          " off w = idle over the byte-for-byte window's by > 50 ms or stop over it by > 5 % + 50 ms")
    print("arm | a | behind | idle | stuck | sum of stops, s | off w | idle, gestures only: as is / drop / rtt / loss")
    for x in ARMS:
        for ad in sorted({k[0] for k in by}):
            ig = [k for k in idle[(x, ad)] if k[4] in GESTURES]
            per = " / ".join(str(sum(k[1] == c for k in ig)) for c in ("base", "drop", "rtt", "loss"))
            ow = len(off_w[(x, ad)]) if x[2:3] in ("q", "p") else "—"
            print(f"{x} | {ad} | {len(behind[(x, ad)])} | {len(idle[(x, ad)])} | {stuck[(x, ad)]} | {total[(x, ad)] / 1000:.0f} | {ow} | {per}")
    for name, d in (("idle", idle), ("off w", off_w)):
        for (x, ad), keys in sorted(d.items()):
            if x[2:3] in ("q", "p", "w"):
                print(f"  {name} {x} a={ad}: " + "; ".join(" ".join(map(str, k[1:])) for k in keys))
    if "--table" in sys.argv:
        show = ["T", "S", "S+w1MB", "S+w2MB", "S+q2MB", "S+q4MB", "S+p1MB", "S+p2MB", "S+p4MB"]
        print("\nc725 and c725q, FLICK / JUMPS / BURST stops, ms: " + " | ".join(show))
        for ad in sorted({k[0] for k in by}):
            for cond in ("base", "drop", "rtt", "loss"):
                for sz in ("2.1M", "4.8M"):
                    for link in ("c725", "c725q", "r40", "r150"):
                        cells = [by.get((ad, cond, sz, link, c)) for c in ("FLICK", "JUMPS", "BURST")]
                        if None in cells:
                            continue
                        print(f"a={ad} {cond} {sz} {link} | " + " | ".join(" / ".join(stop(c[x]) for c in cells) for x in show)
                              + " | idle " + ", ".join(str(sum(c[x]["linkIdleMs"] for c in cells)) for x in show))


if __name__ == "__main__":
    main()
