#!/usr/bin/env python3
"""Round 2's pairs from round 1's spread: each measure's chance, at n pairs, that the interval of the median paired
difference (worker − page) settles against its smallest difference that matters. docs/phone-rows/round-2.md §Sizes

  python3 lab/devices/round_size.py docs/phone-rows/raw/2026-11-22-cell3d/round3d
"""

import json
import random
import statistics as st
import sys
from math import comb
from pathlib import Path

# ms, but cine: frames of 100 due. round-2.md §Sizes says why each.
SDM = {"frame-change idle": 16.7, "frame-change busy": 16.7, "cine idle": 1, "cine busy": 1,
       "exact idle": 16.7, "exact busy": 16.7, "fill": 220, "first picture": 41}
PAIRS = (12, 16, 20, 24, 32)
DRAWS = 20000


def loads(rows: Path) -> list[dict]:
    """Round 1's 48 loads in run order, each reduced as next-round-results.md §Cell 3 *Reductions*."""
    by = {}
    for run, name in enumerate(("beacon-cell3.jsonl", "beacon-cell3-rest.jsonl")):
        for line in open(rows / name):
            r = json.loads(line)
            x = by.setdefault((run, r["step"]), {"view": r["view"], "first": r["at"], "label": None})
            x["first"] = min(x["first"], r["at"])
            kind = r["kind"]
            if kind == "load":
                x["fill"] = r["fillMs"]
            elif kind == "label" and x["label"] is None:
                x["label"] = r["at"]
            elif kind == "frameChange":
                for busy in (False, True):
                    x[f"frame-change {'busy' if busy else 'idle'}"] = st.median(s["ms"] for s in r["steps"] if s["busy"] == busy)
            elif kind == "cine":
                x[f"cine {'busy' if r['busy'] else 'idle'}"] = max(0, r["due"] - r["painted"])
            elif kind == "exactFrame":
                x[f"exact {'busy' if r['busy'] else 'idle'}"] = r["ms"]
    out = [by[k] for k in sorted(by)]
    for x in out:
        x["first picture"] = x["label"] - x["first"]
    return out


def k_of(n: int) -> int:
    """The largest order statistic k whose interval [k, n + 1 − k] still covers the median with at least 95 %."""
    k = 1
    while 1 - 2 * sum(comb(n, j) for j in range(k + 1)) / 2**n >= 0.95:
        k += 1
    return k


def verdict(lo: float, hi: float, sdm: float) -> str:
    if hi < -sdm:
        return "worker"
    if lo > sdm:
        return "page"
    return "tie" if -sdm < lo and hi < sdm else "undecided"


def main() -> None:
    seq = loads(Path(sys.argv[1]))
    pairs = [(a, b) if a["view"] == "page" else (b, a) for a, b in zip(seq[::2], seq[1::2])]
    random.seed(1)
    for m, sdm in SDM.items():
        diffs = [w[m] - p[m] for p, w in pairs]
        s = sorted(diffs)
        row = [f"{m}: page {st.median(p[m] for p, _ in pairs):.1f}, w−p {st.median(s):.1f} [{s[6]:.1f}, {s[17]:.1f}], SDM {sdm}"]
        for n in PAIRS:
            k = k_of(n)
            counts = {}
            for _ in range(DRAWS):
                r = sorted(random.choices(diffs, k=n))
                v = verdict(r[k - 1], r[n - k], sdm)
                counts[v] = counts.get(v, 0) + 1
            top = max(counts, key=counts.get)
            row.append(f"{n}: {top} {100 * counts[top] / DRAWS:.0f} %")
        print(" | ".join(row))


if __name__ == "__main__":
    main()
