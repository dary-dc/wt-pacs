# BBR-RATE-SAMPLE-FIX-REVIEW: AR2's run re-derived from its rows, written without reading verdict.py's rate2 code.
import json, random, statistics as st, sys

LINK = {"LOSS": 20_000_000 / 8, "DEEP18": 18_000_000 / 8}
rows = [json.loads(l) for l in open(sys.argv[1])]
med = st.median

def kept(form, cell, arm, key):
    return [r[key] for r in rows if (r["form"], r["cell"], r["label"]) == (form, cell, arm) and not r["void"] and r.get(key) is not None]

def boot(a, b, n=10000, seed=7):
    g = random.Random(seed)
    xs = sorted(med([g.choice(a) for _ in a]) / med([g.choice(b) for _ in b]) for _ in range(n))
    return med(a) / med(b), xs[int(0.025 * n)], xs[int(0.975 * n)]

def word(a, b):
    r, lo, hi = boot(a, b)
    floor = max(30 / med(b), 0.05)
    w = "costs" if r > 1 + floor and lo > 1 else "helps" if r < 1 - floor and hi < 1 else "tie"
    return f"{r:.3f} [{lo:.3f}-{hi:.3f}] {w} (n {len(a)},{len(b)})", w

def at(series, ms):
    v = 0
    for t, e in series:
        if t <= ms: v = e
    return v

print(len(rows), "rows;", sum(r["void"] for r in rows), "void")
for form in LINK:
    for arm in ("AB", "AR", "AR2"):
        vs = [r for r in rows if r["form"] == form and r["label"] == arm]
        tr = [r["trace"][0] for r in vs]
        ests = "  ".join(f"{ms}:{med(at(t['series'], ms) for t in tr) / LINK[form]:.2f}" for ms in (250, 500, 1000))
        blown = sum(r["server"]["lost_bytes"] > 1_000_000 for r in vs)
        print(f"{form:6} {arm:3} n{len(vs)} est {ests}  taken250 {med(t['takenFirst250'] for t in tr)}  peak med {med(t['estMax'] for t in tr) / LINK[form]:.2f} max {max(t['estMax'] for t in tr) / LINK[form]:.2f}  blown {blown}/{len(vs)}")
START = [("LOSS", "J1", "firstShown"), ("LOSS", "X", "firstShown"), ("DEEP18", "J1", "firstShown"), ("DEEP18", "X", "firstShown"), ("LOSS", "X", "exactMs"), ("DEEP18", "X", "exactMs")]
words = {}
for test, base in (("AR", "AB"), ("AR2", "AB"), ("AR2", "AR")):
    print(f"\n{test}/{base}")
    for form in LINK:
        for cell in ("J1", "X"):
            for key in ("firstShown", "fillMs", "jumpMs" if cell == "J1" else "exactMs"):
                s, w = word(kept(form, cell, test, key), kept(form, cell, base, key))
                words[(test, base, form, cell, key)] = w
                print(f"  {form:6} {cell} {key:10} {s}")
ar = [k for k in START if words[("AR", "AB", *k)] == "costs"]
ar2 = [k for k in START if words[("AR2", "AB", *k)] == "costs"]
print("\nAR costs on", len(ar), "start readings; AR2 on", len(ar2))
print("verdict:", "not reproduced" if len(ar) < 2 else "goes with the departure" if not ar2 else "stays" if set(ar) <= set(ar2) else "partly")
print("AR2/AR start words:", [words[("AR2", "AR", *k)] for k in START])
