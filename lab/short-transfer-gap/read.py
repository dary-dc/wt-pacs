#!/usr/bin/env python3
"""The rule of docs/transport/evidence/short-transfers-against-http3.md over run.mjs's rows: per round X ÷ Y − 1 of the
last-frame times, its median and 95 % bootstrap interval; round 0 dropped; void checks listed.

  read.py ROWS.jsonl X:Y [X:Y ...] [--field last|frame0]
"""
import json
import random
import statistics
import sys


def interval(values, resamples=10_000, seed=1):
    rng = random.Random(seed)
    meds = sorted(statistics.median(rng.choices(values, k=len(values))) for _ in range(resamples))
    return meds[int(0.025 * resamples)], meds[int(0.975 * resamples) - 1]


def main(argv):
    field = argv[argv.index("--field") + 1] if "--field" in argv else "last"
    pairs = [a for a in argv[2:] if ":" in a]
    rows = [json.loads(line) for line in open(argv[1])]
    void = [r for r in rows if r.get("void")]
    for r in void:
        print(f"void round {r['round']} {r['arm']}: {r['void']}")
    by = {}
    for r in rows:
        if r["round"] > 0 and not r.get("void"):
            by.setdefault(r["round"], {})[r["arm"]] = r[field]
    arms = sorted({a for d in by.values() for a in d})
    for a in arms:
        v = [d[a] for d in by.values() if a in d]
        print(f"{a:3} {field} median {statistics.median(v):7.1f} ms  min {min(v):7.1f}  max {max(v):7.1f}  n {len(v)}")
    for p in pairs:
        x, y = p.split(":")
        ratios = [d[x] / d[y] - 1 for d in by.values() if x in d and y in d]
        lo, hi = interval(ratios)
        print(f"{x} / {y} - 1: {100 * statistics.median(ratios):+.1f} % [{100 * lo:+.1f}, {100 * hi:+.1f}]  rounds {len(ratios)}")


if __name__ == "__main__":
    main(sys.argv)
