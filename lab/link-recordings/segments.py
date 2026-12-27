#!/usr/bin/env python3
"""The behaviours a mahimahi trace holds, by the thresholds of
`docs/transport/evidence/links-from-recordings.md` §Protocol, one line per trace:

  steady   the 30 s window whose 1 s rates vary least (coefficient of variation)
  fall     a 2 s mean at least 2x the next 2 s mean; rise the reverse; events at least 5 s apart
  gap      a run with no delivery opportunity of at least 99 ms; also counted at 156 ms

usage: segments.py TRACE [TRACE ...]      (--json: one object per trace)
"""
import json
import sys

MTU_BITS = 1500 * 8
FACTOR, HALF_S, APART_S, STEADY_S = 2.0, 2, 5, 30
GAPS_MS = (99, 156)


def load(path):
    with open(path, "rb") as f:
        return [int(x) for x in f.read().split()]


def per_second(ms):
    counts = [0] * (ms[-1] // 1000 + 1)
    for t in ms:
        counts[t // 1000] += 1
    return [c * MTU_BITS / 1e6 for c in counts[:-1]]


def steps(mbit, rising):
    events, last = [], -APART_S
    for t in range(HALF_S, len(mbit) - HALF_S + 1):
        before = sum(mbit[t - HALF_S:t]) / HALF_S
        after = sum(mbit[t:t + HALF_S]) / HALF_S
        hi, lo = (after, before) if rising else (before, after)
        ratio = hi / lo if lo > 0 else float("inf")
        if ratio >= FACTOR and t - last >= APART_S:
            events.append((t, round(before, 2), round(after, 2)))
            last = t
    return events


def steadiest(mbit):
    best = None
    for t in range(0, len(mbit) - STEADY_S + 1):
        w = mbit[t:t + STEADY_S]
        mean = sum(w) / STEADY_S
        if mean <= 0:
            continue
        cov = (sum((x - mean) ** 2 for x in w) / STEADY_S) ** 0.5 / mean
        if best is None or cov < best[1]:
            best = (t, round(cov, 3), round(mean, 2))
    return best


def gaps(ms, floor):
    return [(a, b - a) for a, b in zip(ms, ms[1:]) if b - a >= floor]


def summary(path):
    ms = load(path)
    mbit = per_second(ms)
    long_gaps = gaps(ms, GAPS_MS[0])
    return {
        "trace": path,
        "seconds": len(mbit),
        "mean_mbit": round(len(ms) * MTU_BITS / ms[-1] / 1e3, 2),
        "steady": steadiest(mbit),
        "falls": steps(mbit, False),
        "rises": steps(mbit, True),
        "gaps": {f"ge{g}ms": sum(1 for _, d in long_gaps if d >= g) for g in GAPS_MS},
        "longest_gaps": sorted(long_gaps, key=lambda x: -x[1])[:5],
    }


def main():
    paths = [a for a in sys.argv[1:] if a != "--json"]
    if not paths:
        sys.exit(__doc__)
    for p in paths:
        s = summary(p)
        if "--json" in sys.argv:
            print(json.dumps(s))
            continue
        steady = s["steady"]
        print(f"{p}: {s['seconds']} s, mean {s['mean_mbit']} Mbit; steady 30 s from {steady[0]} s, "
              f"CoV {steady[1]} at {steady[2]} Mbit; falls {len(s['falls'])}, rises {len(s['rises'])}; "
              f"gaps >=99 ms {s['gaps']['ge99ms']}, >=156 ms {s['gaps']['ge156ms']}; longest {s['longest_gaps'][:3]}")


if __name__ == "__main__":
    main()
