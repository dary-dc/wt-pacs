"""ORDERED-LIST-ONLY-TRIAL-FIX-2: each changed figure from the committed rows.
python3 check.py lab/want-message/rows/lists-only-against-today.jsonl"""
import json, sys
from collections import Counter, defaultdict

rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
void = defaultdict(Counter)
for r in rows:
    void[(r["link"], r["cell"])][r["arm"]] += 1
    void[(r["link"], r["cell"])][r["arm"] + "v"] += bool(r.get("void") or r.get("error"))
print("cells with an arm past one in four VOID (VOID of visits, T L6 L2):")
for (link, cell), c in sorted(void.items()):
    if any(c[a + "v"] * 4 > c[a] for a in ("T", "L6", "L2")):
        print(f"  {link} {cell}: " + ", ".join(f"{a} {c[a+'v']}/{c[a]}" for a in ("T", "L6", "L2")))
print("c725, frames landed in each step's wait, per counted visit:")
for cell, k in (("FLICK", 0), ("JUMPS", 1), ("JUMPS", 2)):
    for arm in ("L6", "L2"):
        n = Counter()
        for r in rows:
            if (r["link"], r["cell"], r["arm"]) != ("c725", cell, arm) or r.get("void") or r.get("error"):
                continue
            t0, w = r["stepAt"][k], r["steps"][k]
            n[sum(1 for f in r["landed"] if f.get("lastByte") and t0 <= f["lastByte"] <= t0 + w + 1)] += 1
        print(f"  {cell} step {k + 1}: {arm} " + ", ".join(f"{m} frames in {v}" for m, v in sorted(n.items())))
