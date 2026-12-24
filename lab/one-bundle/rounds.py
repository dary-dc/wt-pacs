"""The rounds a form needs before rule.py can decide it: for n = 12, 24, ..., the chance that the 95 % round-paired
interval of a ruled reading against PR is at most twice its margin, n pairs drawn from the rows' own paired Δ.

    python3 lab/one-bundle/rounds.py FORM ARM rows.jsonl [more.jsonl ...]
"""
import json
import random
import statistics
import sys

DRAWS, BOOT, CHANCE, LIMIT = 200, 1000, 0.9, 480


def width(deltas, rng):
    meds = sorted(statistics.median(rng.choices(deltas, k=len(deltas))) for _ in range(BOOT))
    return meds[int(0.975 * BOOT) - 1] - meds[int(0.025 * BOOT)]


def main(form, arm, paths):
    rows = [json.loads(line) for p in paths for line in open(p) if line.strip()]
    good = [r for r in rows if r["form"] == form and not r.get("error") and not r.get("void")]
    rng = random.Random(1223)
    for key, cell in (("xMs", "X"), ("jumpMs", "XJ")):
        base = {r["round"]: r[key] for r in good if r["cell"] == cell and r["label"] == "PR"}
        pairs = [(r[key], base[r["round"]]) for r in good if r["cell"] == cell and r["label"] == arm and r["round"] in base]
        deltas = [a - b for a, b in pairs]
        margin = 0.1 * statistics.median(b for _, b in pairs)
        n = 12
        while n <= LIMIT:
            hit = sum(width(rng.choices(deltas, k=n), rng) <= 2 * margin for _ in range(DRAWS)) / DRAWS
            if hit >= CHANCE:
                break
            n += 12
        print(f"{form} {key} {arm} vs PR: {len(deltas)} pairs, margin {margin:.0f}, "
              f"{'over ' + str(LIMIT) if n > LIMIT else n} rounds for width <= {2 * margin:.0f} with chance {CHANCE}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
