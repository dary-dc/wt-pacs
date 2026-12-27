#!/usr/bin/env python3
"""Each drain round's read against the least, by the drain's size in packets, and the two reads before each let-go."""
import collections
import json
import re
import sys

LINE = re.compile(r'least_ms=([\d.]+) rate_mbit_s=([\d.e-]+) read_least_ms=([\d.]+) verdict="([\w-]+)"')
MTU, PASS, OFFSET_MAX = 1452, 1.25, 1.45


def reads(path):
    for row in map(json.loads, open(path)):
        link = row.get("link") or row["cell"]
        yield link, [tuple(map(float, m.groups()[:3])) + (m.group(4),) for m in map(LINE.search, row["drain"]) if m]


def main(paths):
    by_size, pairs = collections.defaultdict(lambda: [0, 0, []]), collections.Counter()
    for path in paths:
        for link, drains in reads(path):
            for i, (least, rate, read, verdict) in enumerate(drains):
                packets = rate * 1e6 / 8 * least / 1000 / MTU
                bin_ = next(b for b in (8, 16, 32, float("inf")) if packets < b)
                cell = by_size[(link, bin_)]
                cell[0] += 1
                if read > PASS * least:
                    cell[1] += 1
                    cell[2].append(round(read - least, 1))
                if verdict == "let-go":
                    pairs[(link, "".join("o" if r / l <= OFFSET_MAX else "Q" for l, _, r, _ in drains[i - 1:i + 1]))] += 1
    print("link, drain under N packets: reads, misses, the misses' excess over the least (ms)")
    for (link, bin_), (n, miss, excess) in sorted(by_size.items()):
        print(f"  {link} <{bin_}: {n}, {miss}, {sorted(excess)}")
    print(f"the two reads before each let-go: o = at most {OFFSET_MAX} x the least, Q = above it")
    for (link, kinds), n in sorted(pairs.items()):
        print(f"  {link} {kinds}: {n}")


if __name__ == "__main__":
    main(sys.argv[1:])
