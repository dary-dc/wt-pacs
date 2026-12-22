"""The tries in a seeded order: every arm (cell x frame size) once a round, shuffled, each cut at a seeded fraction."""
import argparse
import json
import random

CELLS = {"10M-40": (10_000, 40), "10M-80": (10_000, 80), "50M-40": (50_000, 40), "50M-80": (50_000, 80)}
# Frame index in the packed series -> its bytes; frame 0 is the warm frame asked first on every session.
FRAMES = {1: 30_000, 2: 262_144, 3: 1_000_000}
WARM = 0


def plan(rounds, seed, cells=CELLS, frames=FRAMES):
    rng = random.Random(seed)
    arms = [(c, f) for c in cells for f in frames]
    tries = []
    for rnd in range(rounds):
        rng.shuffle(arms)
        for cell, frame in arms:
            rate, rtt = cells[cell]
            tries.append({"try": len(tries), "round": rnd, "cell": cell, "rateKbit": rate, "rttMs": rtt,
                          "warm": WARM, "frame": frame, "bytes": frames[frame],
                          "cut": round(0.1 + 0.8 * rng.random(), 3)})
    return tries


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rounds", type=int, required=True)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--cells", default=",".join(CELLS))
    a = ap.parse_args()
    for t in plan(a.rounds, a.seed, {c: CELLS[c] for c in a.cells.split(",")}):
        print(json.dumps(t))
