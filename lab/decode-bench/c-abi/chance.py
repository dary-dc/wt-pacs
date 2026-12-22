"""python3 lab/decode-bench/c-abi/chance.py raw/frame.json: how often summary.mjs's --aa rule calls a cell resolved
when the arms are one build. Null 1: cabi and parA exchanged within a round, all 2^10 swaps. Null 2: all three arms
exchanged within a round, 20 000 seeded draws. docs/decode/evidence/htj2k-binding.md §Verdict"""
import itertools
import json
import math
import random
import statistics
import sys

median = statistics.median
DRAWS = 20000


def call(rounds):
    band = sorted(r["parA"] / r["par"] for r in rounds)[1:-1]
    m = median(r["cabi"] / r["par"] for r in rounds)
    return "slow" if m > band[-1] else "fast" if m < band[0] else ""


def swapped(rounds):
    for flips in itertools.product([False, True], repeat=len(rounds)):
        yield [dict(r, parA=r["cabi"], cabi=r["parA"]) if f else r for r, f in zip(rounds, flips)]


def shuffled(rounds, rng):
    for _ in range(DRAWS):
        drawn = []
        for r in rounds:
            v = [r["par"], r["parA"], r["cabi"]]
            rng.shuffle(v)
            drawn.append(dict(zip(("par", "parA", "cabi"), v)))
        yield drawn


def rates(draws):
    calls = [call(d) for d in draws]
    return calls.count("slow") / len(calls), sum(c != "" for c in calls) / len(calls)


cells = {}
for row in json.load(open(sys.argv[1])):
    arm = row["variant"].split("-")[1]
    cells.setdefault((row["set"], row["throttle"]), {}).setdefault(row["round"], {})[arm] = median(row["ms"])

rng = random.Random(1)
slow1 = any1 = slow2 = any2 = 0.0
observed = {"slow": 0, "fast": 0, "": 0}
for key in sorted(cells):
    rounds = [cells[key][k] for k in sorted(cells[key])]
    seen = call(rounds)
    observed[seen] += 1
    s1, a1 = rates(swapped(rounds))
    s2, a2 = rates(shuffled(rounds, rng))
    slow1, any1, slow2, any2 = slow1 + s1, any1 + a1, slow2 + s2, any2 + a2
    print(f"{key[0]} {key[1]}x observed {seen or 'within'}; P(slow) {s1:.3f} / {s2:.3f}; P(either) {a1:.3f} / {a2:.3f}")
print(f"observed of {len(cells)}: {observed['slow']} slow, {observed['fast']} fast")
print(f"expected resolved cells under null 1 / null 2: slow {slow1:.2f} / {slow2:.2f}, either side {any1:.2f} / {any2:.2f}")
for lam in (slow1, slow2):
    p = 1 - math.exp(-lam) * sum(lam**k / math.factorial(k) for k in range(observed["slow"]))
    print(f"P({observed['slow']} or more slow cells | expected {lam:.2f}), Poisson: {p:.3f}")
