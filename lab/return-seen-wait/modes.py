"""The change against today's by slow-mode counts, and §8's rule. return-seen-wait.md §8

    python3 lab/return-seen-wait/modes.py ROWS.jsonl
"""
import json
import sys
from math import comb

ARMS = ("N", "N2", "F")


def slow(row):
    steps = row["steps"]
    if row["cell"] == "RETURN":
        return steps[-1] > 600
    if row["cell"] == "SIL30":
        return steps.index(max(steps)) == 15
    return max(steps) > 300


def fisher_more(k_f, n_f, k_c, n_c):
    """One-sided Fisher's exact p that F holds k_f or more of the k_f + k_c slow visits by chance."""
    k, n = k_f + k_c, n_f + n_c
    return sum(comb(k, x) * comb(n - k, n_f - x) for x in range(k_f, min(k, n_f) + 1)) / comb(n, n_f)


def fisher_fewer(k_f, n_f, k_c, n_c):
    k, n = k_f + k_c, n_f + n_c
    return sum(comb(k, x) * comb(n - k, n_f - x) for x in range(max(0, n_f - (n - k)), k_f + 1)) / comb(n, n_f)


rows = [json.loads(line) for line in open(sys.argv[1]) if line.strip()]
kept = [r for r in rows if not r.get("error") and not r.get("void") and r.get("steps")]
print(f"{len(rows)} visits, {len(kept)} kept, {len(rows) - len(kept)} void or failed\n")
print("| cell | N | N2 | F | bound | Fisher p (F against N + N2) | moves |\n| --- | --- | --- | --- | --- | --- | --- |")
moved = {}
for c in ("SCROLL", "SIL30", "RETURN"):
    k, n = {}, {}
    for a in ARMS:
        got = [r for r in kept if r["cell"] == c and r["label"] == a]
        k[a], n[a] = sum(map(slow, got)), len(got)
    gap = abs(k["N"] - k["N2"])
    if c == "RETURN":
        bound = min(k["N"], k["N2"])
        p = fisher_fewer(k["F"], n["F"], k["N"] + k["N2"], n["N"] + n["N2"])
        moved[c] = k["F"] < bound and p < 0.05
    else:
        bound = max(k["N"], k["N2"]) + gap
        p = fisher_more(k["F"], n["F"], k["N"] + k["N2"], n["N"] + n["N2"])
        moved[c] = k["F"] > bound and p < 0.10
    cells = " | ".join(f"{k[a]} of {n[a]}" for a in ARMS)
    print(f"| {c} | {cells} | {bound} | {p:.3f} | {'yes' if moved[c] else 'no'} |")
ok = moved["RETURN"] and not moved["SCROLL"] and not moved["SIL30"]
print("\nThe rule: RETURN falls:", moved["RETURN"], "| SCROLL rises:", moved["SCROLL"], "| SIL30 rises:", moved["SIL30"],
      "->", "proposed" if ok else "not proposed")
