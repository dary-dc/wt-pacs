"""KEEP-AHEAD-DEPTH-FIX-REVIEW: §9.1 recomputed from rows/one-way.jsonl by its own reading (not summary.py)."""
import json, re, sys, collections
from statistics import median
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
print(len(rows), "visits; rounds", sorted({r["round"] for r in rows}))
void = [(r["round"], r["label"], r["cell"]) for r in rows if r.get("void") or r.get("error")]
print("void/failed", len(void), "by arm", dict(collections.Counter(v[1] for v in void)), "by cell", dict(collections.Counter(v[2] for v in void)))
print("first t", min(r["t"] for r in rows), "last t", max(r["t"] for r in rows))
print("step counts", dict(collections.Counter((r["cell"], len(r["steps"])) for r in rows)))
k = [r for r in rows if not r.get("void") and not r.get("error")]
def over(r):
    m = re.search(r"server->client sent \d+ lost \d+ overflowed (\d+)", r["udp"]); return int(m.group(1))
def w(r): return r["steps"][-1] if r["cell"].startswith("JUMP") else sum(r["steps"])
arms = ["N", "N2", "K2C", "K2O"]
for c in ["SCROLL", "SIL17", "JUMP", "JUMPMOVE"]:
    med = {}
    for a in arms:
        g = [r for r in k if r["cell"] == c and r["label"] == a]
        med[a] = median(w(r) for r in g)
        mb = median(r["arrivals"]["bytes"] for r in g) / 1e6
        extra = ""
        if c.startswith("JUMP"):
            js = sorted(w(r) for r in g); fast = [j for j in js if j < 900]
            extra = f" slow {len(js)-len(fast)} of {len(js)}; fast median {median(fast) if fast else '-'}; jumps {js}"
            if c == "JUMPMOVE": extra += f"; move sum median {median(sum(r['steps'][:-1]) for r in g)}"
        print(f"{c:8} {a:4} n={len(g)} median {med[a]:.0f} (−N {med[a]-med.get('N', med[a]):+.0f}) MB {mb:.1f}{extra}")
    print(f"{c:8} floor |N2−N| = {abs(med['N2']-med['N']):.0f}")
print("\njump vs overflow (kept):")
for r in k:
    if r["cell"].startswith("JUMP"):
        j = w(r); o = over(r)
        if (j >= 900) != (o > 1000): print("  mismatch", r["round"], r["label"], r["cell"], j, o)
slow_o = [over(r) for r in k if r["cell"].startswith("JUMP") and w(r) >= 900]
fast_o = sorted(over(r) for r in k if r["cell"].startswith("JUMP") and w(r) < 900)
print(" slow jumps", len(slow_o), "overflow range", min(slow_o), max(slow_o), "; fast jumps", len(fast_o), "overflow", fast_o)
gaps = sorted(w(r) for r in k if r["cell"].startswith("JUMP")); print(" jumps between 800 and 1100:", [j for j in gaps if 800 <= j <= 1100])
