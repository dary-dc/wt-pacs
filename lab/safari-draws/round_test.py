"""Chrome's paint cost, before against after, at the level of whole rounds: the difference of the medians of each
round's median, and its two-sided permutation p. Usage: round_test.py RUN... (directories under rows/).
docs/client/evidence/bitmap-hand-off.md §7"""
import json
import random
import statistics
import sys
from pathlib import Path

ROWS = Path(__file__).parent / "rows"
SHUFFLES = 20000


def permutation_p(before, after, seed=1):
    observed = statistics.median(after) - statistics.median(before)
    pool, n, rnd, hits = before + after, len(before), random.Random(seed), 0
    for _ in range(SHUFFLES):
        rnd.shuffle(pool)
        hits += abs(statistics.median(pool[n:]) - statistics.median(pool[:n])) >= abs(observed)
    return observed, hits / SHUFFLES


for run in sys.argv[1:]:
    for image in ["macos-15", "macos-26"]:
        rows = sorted((json.loads(l) for l in open(ROWS / run / image / "rows.jsonl")), key=lambda r: r["order"])
        for measure in ["steps", "cine"]:
            medians = {t: [round(statistics.median(r[measure]), 1) for r in rows if r["arm"] == f"chrome-wt-cost-{t}"]
                       for t in ["before", "after"]}
            observed, p = permutation_p(medians["before"], medians["after"])
            print(f"{run} {image} {measure}: {len(medians['before'])} rounds a tree, {observed:+.1f} ms, p = {p:.3f}")
