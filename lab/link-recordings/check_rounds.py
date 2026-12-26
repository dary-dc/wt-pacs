#!/usr/bin/env python3
"""The relay check's counted runs: the windows of
`docs/transport/evidence/links-from-recordings.md` §Protocol, three rounds, each in a seeded order.

usage: check_rounds.py --out rows.jsonl [--rounds 3]
"""
import argparse
import os
import random
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TRACES = os.path.join(HERE, "..", ".traces", "links")
STEP = os.path.join(HERE, "..", "scripts", "gen_step_trace.py")
WINDOWS = {
    "W1": ("5g-mid-stationary-2024.trace", 533, 30),
    "W2": ("5g-mid-driving-2024.trace", 995, 20),
    "W3": ("lte-driving-2013.trace", 15, 30),
    "W4": ("5g-lte-driving-2020.trace", 340, 60),
}
FLAT_MBIT = (50, 100, 150, 250)


def main():
    ap = argparse.ArgumentParser(usage=__doc__)
    ap.add_argument("--out", required=True)
    ap.add_argument("--rounds", type=int, default=3)
    args = ap.parse_args()
    runs = {k: (os.path.join(TRACES, f), s, n) for k, (f, s, n) in WINDOWS.items()}
    tmp = tempfile.mkdtemp()
    for mbit in FLAT_MBIT:
        path = os.path.join(tmp, f"flat-{mbit}.trace")
        with open(path, "w") as f:
            subprocess.run([sys.executable, STEP, f"{mbit * 1000}:10000"], stdout=f, check=True)
        runs[f"C{mbit}"] = (path, 0, 10)
    for r in range(args.rounds):
        order = sorted(runs)
        random.Random(20261226 + r).shuffle(order)
        for name in order:
            path, start, length = runs[name]
            subprocess.run([sys.executable, "-I", os.path.join(HERE, "relay_check.py"), path, str(start), str(length),
                            "--label", f"{name} round {r}", "--out", args.out], check=True)


if __name__ == "__main__":
    main()
