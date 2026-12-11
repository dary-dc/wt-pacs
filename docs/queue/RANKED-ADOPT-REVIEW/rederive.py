"""RANKED-ADOPT-REVIEW: the check's verdict re-derived from rows.jsonl, from the rule in docs/queue/RANKED-ADOPT.md alone.
    python3 rederive.py rows.jsonl [--with-void] [--seed N]"""
import json, random, statistics as st, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
with_void = "--with-void" in sys.argv
seed = int(sys.argv[sys.argv.index("--seed") + 1]) if "--seed" in sys.argv else 7
med = st.median
def boot(a, b, n=4000):
    g = random.Random(seed)
    rs = sorted(med([g.choice(a) for _ in a]) / med([g.choice(b) for _ in b]) for _ in range(n))
    return rs[int(.025 * n)], rs[int(.975 * n) - 1]
tally = {"costs": 0, "helps": 0, "tie": 0}; prov = 0; lines = []
for form in ("CLEAN", "LTE", "LOSS", "DEEP103", "DEEP18"):
    for cell in ("J1", "J3", "K"):
        for metric in ("jump", "fill"):
            get = (lambda r: r["jumpMs"]) if metric == "jump" else (lambda r: r["refillMs"] if cell == "K" else r["fillMs"])
            arm = lambda a: [get(r) for r in rows if r["label"] == a and r["form"] == form and r["cell"] == cell
                             and not r.get("error") and (with_void or not r.get("void"))]
            p, aa, a = arm("P"), arm("AA"), arm("A")
            floor = max(.05, 30 / med(p), abs(med(aa) / med(p) - 1))
            r = med(a) / med(p); lo, hi = boot(a, p)
            v = "helps" if r < 1 - floor and hi < 1 else "costs" if r > 1 + floor and lo > 1 else "tie"
            few = min(len(p), len(a)) < 4; prov += few
            tally[v] += 1
            lines.append(f"{form:8} {cell:3} {metric:4} n P {len(p)} A {len(a)}  A/P x{r:.3f} [{lo:.3f}-{hi:.3f}] floor {floor:.3f}  {v}{'?' if few else ''}")
print("\n".join(lines)); print(tally, "provisional", prov)
