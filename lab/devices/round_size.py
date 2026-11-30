#!/usr/bin/env python3
"""Round 2's pairs from round 1's spread: each measure's chance, at n pairs, that its interval settles against its
smallest difference that matters, round 1's 24 paired differences resampled. docs/phone-rows/round-2.md §Sizes

  python3 lab/devices/round_size.py docs/phone-rows/raw/2026-11-22-cell3d/round3d
"""

import random
import sys
from pathlib import Path

from round_read import SDM, k_of, pairs

PAIRS = (12, 16, 20, 24, 32)
DRAWS = 20000


def settles(d: list[float], sdm: float) -> str:
    n, k = len(d), k_of(len(d))
    lo, hi = d[k - 1], d[n - k]
    return "worker" if hi < -sdm else "page" if lo > sdm else "tie" if -sdm < lo and hi < sdm else "undecided"


def main() -> None:
    ps = pairs(Path(sys.argv[1]), "3", "-cell3")
    random.seed(1)
    for m, sdm in SDM.items():
        diffs = [w[m] - p[m] for p, w in ps if m in p and m in w]
        if not diffs:
            continue
        row = [f"{m}, SDM {sdm}"]
        for n in PAIRS:
            counts = {}
            for _ in range(DRAWS):
                v = settles(sorted(random.choices(diffs, k=n)), sdm)
                counts[v] = counts.get(v, 0) + 1
            top = max(counts, key=counts.get)
            row.append(f"{n}: {top} {100 * counts[top] / DRAWS:.0f} %")
        print(" | ".join(row))


if __name__ == "__main__":
    main()
