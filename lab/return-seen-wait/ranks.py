"""The change against today's by ranks on RETURN and JUMP, and §11's rule. return-seen-wait.md §11

    python3 lab/return-seen-wait/ranks.py ROWS.jsonl
"""
import json
import random
import sys

DRAWS = 200_000


def ranks(values):
    """Mid-ranks, 1-based, ties sharing their mean rank."""
    order = sorted(range(len(values)), key=values.__getitem__)
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def lower(a, b, seed=1):
    """P(a's waits faster) as U / (len a * len b), and the one-sided permutation p that a's rank sum is this low by chance."""
    r = ranks(a + b)
    observed = sum(r[: len(a)])
    u = observed - len(a) * (len(a) + 1) / 2
    rng = random.Random(seed)
    hits = 0
    for _ in range(DRAWS):
        rng.shuffle(r)
        hits += sum(r[: len(a)]) <= observed
    return 1 - u / (len(a) * len(b)), (hits + 1) / (DRAWS + 1)


def main():
    rows = [json.loads(line) for line in open(sys.argv[1]) if line.strip()]
    kept = [r for r in rows if not r.get("error") and not r.get("void") and r.get("steps")]
    print(f"{len(rows)} visits, {len(kept)} kept, {len(rows) - len(kept)} void or failed; permutation, {DRAWS} draws, seed 1\n")
    wait = {(c, a): sorted(r["steps"][-1] for r in kept if r["cell"] == c and r["label"] == a)
            for c in ("RETURN", "JUMP") for a in ("N", "N2", "F")}
    print("| cell | arm | visits | median | range |\n| --- | --- | --- | --- | --- |")
    for (c, a), w in wait.items():
        median = (w[(len(w) - 1) // 2] + w[len(w) // 2]) / 2
        print(f"| {c} | {a} | {len(w)} | {median:g} | {w[0]} to {w[-1]} |")
    ret_f, ret_p = lower(wait["RETURN", "F"], wait["RETURN", "N"] + wait["RETURN", "N2"])
    jump_slower, jump_p = lower(wait["JUMP", "N"] + wait["JUMP", "N2"], wait["JUMP", "F"])
    print("\n| test | P(first faster) | one-sided p |\n| --- | --- | --- |")
    print(f"| RETURN: F faster than N + N2 | {ret_f:.3f} | {ret_p:.4f} |")
    print(f"| JUMP: N + N2 faster than F | {jump_slower:.3f} | {jump_p:.4f} |")
    for c in ("RETURN", "JUMP"):
        f, p = lower(wait[c, "N"], wait[c, "N2"])
        print(f"| {c} noise: N faster than N2 | {f:.3f} | {p:.4f} |")
        f, p = lower(wait[c, "N2"], wait[c, "N"])
        print(f"| {c} noise: N2 faster than N | {f:.3f} | {p:.4f} |")
    falls, rises = ret_p < 0.05, jump_p < 0.10
    print("\nThe rule: RETURN falls:", falls, "| JUMP rises:", rises, "->", "proposed" if falls and not rises else "not proposed")


if __name__ == "__main__":
    main()
