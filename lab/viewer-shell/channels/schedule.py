"""The channels visit's blocks in a seeded order: docs/app/evidence/port-to-worker.md §Protocol.

    python3 schedule.py android|ios > schedule.json
"""
import json
import random
import sys

ARMS = {"android": ["port-worker", "port-main", "listener"], "ios": ["scheme-worker", "socket-worker", "eval-main"]}
SIZES = {"gesture": 11, "frame": 1_210_937}
ROUNDS = 20
SEED = 20261225


def schedule(system: str) -> list[dict]:
    rng = random.Random(SEED)
    blocks = []
    for round_ in range(ROUNDS):
        cells = [(load, size) for load in ("idle", "held") for size in SIZES]
        rng.shuffle(cells)
        for load, size in cells:
            arms = list(ARMS[system])
            rng.shuffle(arms)
            for arm in arms:
                blocks.append({"block": len(blocks), "round": round_, "arm": arm, "load": load, "size": size, "bytes": SIZES[size]})
    return blocks


if __name__ == "__main__":
    json.dump({"messages": 10, "gapMs": 70, "tailMs": 300, "pings": 30, "blocks": schedule(sys.argv[1])}, sys.stdout)
