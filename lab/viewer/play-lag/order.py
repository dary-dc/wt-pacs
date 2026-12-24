"""The campaign's order: every cell once a round, each round shuffled, seed 20261224. Prints "round tree view step cores".
docs/client/evidence/play-outruns-decode.md §Protocol

    python3 lab/viewer/play-lag/order.py [ROUNDS]     default 4
"""
import itertools
import random
import sys

rng = random.Random(20261224)
cells = list(itertools.product(["release", "branch"], ["g8", "g1"], [100, 200], [4, 1]))
for r in range(int(sys.argv[1]) if len(sys.argv) > 1 else 4):
    rng.shuffle(cells)
    for c in cells:
        print(r, *c)
