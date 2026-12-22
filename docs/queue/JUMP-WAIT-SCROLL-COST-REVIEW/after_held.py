#!/usr/bin/env python3
"""Per visit of streams.tsv: each frame sent whole on two streams, and the bytes of a copy received after the frame was
already held (uniform rate between a stream's first and last byte: derived, not measured).

    python3 after_held.py lab/htj2k-transports/rows/jump-wait/scroll-cost/streams.tsv
"""
import collections
import csv
import sys

# Each frame's size, from WT0's ask streams 27-83 in round 0.
SIZES = {2113288: 0, 2117346: 1, 2119162: 2, 2117274: 3, 2127860: 4, 2136212: 5, 2139321: 6, 2139882: 7,
         2145566: 8, 2146492: 9, 2155163: 10, 2154762: 11, 2159215: 12, 2166379: 13, 2162581: 14, 2177024: 15}

rows = collections.defaultdict(list)
for r in csv.DictReader(open(sys.argv[1]), delimiter="\t"):
    if int(r["bytes"]) > 5000:
        rows[r["visit"]].append(r)
for visit in sorted(rows, key=lambda v: (v.split("-")[-1], v)):
    frame = lambda r: SIZES.get(int(r["bytes"]), SIZES.get(int(r["reset_at"] or 0)))
    held = {}
    for r in rows[visit]:
        if frame(r) is not None and r["fin"] == "True":
            held[frame(r)] = min(held.get(frame(r), 1e9), int(r["last"]))
    f0_stop = next((r["stop"] for r in rows[visit] if r["stream"] == "7"), "")
    copies = []
    for r in rows[visit]:
        f, a, b, n = frame(r), int(r["first"]), int(r["last"]), int(r["bytes"])
        if f in held and b > held[f]:
            copies.append(f"f{f} s{r['stream']} {n * (b - max(a, held[f])) / max(1, b - a) / 1e6:.2f} MB after {held[f]} ms")
    print(visit.replace("c40-pilot-", ""), f"f0 stop {f0_stop or '-'} |", "; ".join(copies))
