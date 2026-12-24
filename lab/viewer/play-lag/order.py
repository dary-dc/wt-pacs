"""The campaign's order: every cell once a round, each round shuffled, seed 20261224. Prints "round tree view step cores".
docs/client/evidence/play-outruns-decode.md §Protocol

    python3 lab/viewer/play-lag/order.py [ROUNDS [VIEW STEP CORES]]     default 4 rounds of all 16 cells; or of one view, step and cores, both trees
"""
import itertools
import random
import sys

rng = random.Random(20261224)
cells = list(itertools.product(["release", "branch"], ["g8", "g1"], [100, 200], [4, 1]))
only = sys.argv[2:5]
cells = [c for c in cells if not only or list(map(str, c[1:])) == only]
for r in range(int(sys.argv[1]) if len(sys.argv) > 1 else 4):
    rng.shuffle(cells)
    for c in cells:
        print(r, *c)
