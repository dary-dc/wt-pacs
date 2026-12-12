import json, random, statistics as st, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
pairs = sys.argv[2].split(",")          # e.g. AR/AB,AH/AB,AH/AR
times = json.loads(sys.argv[3])         # {"J1":["firstShown",...],...}
forms = sys.argv[4].split(",")
rng = random.Random(1)
def kept(arm, f, c, k):
    return [r[k] for r in rows if r["label"] == arm and r["form"] == f and r["cell"] == c and not r["void"] and r.get(k) is not None]
def word(a, b):
    if not a or not b: return "unreadable", None, None, None
    ra = st.median(a) / st.median(b)
    bs = sorted(st.median(rng.choices(a, k=len(a))) / st.median(rng.choices(b, k=len(b))) for _ in range(4000))
    lo, hi = bs[100], bs[3899]
    fl = max(30 / st.median(b), 0.05)
    w = "helps" if ra < 1 - fl and hi < 1 else "costs" if ra > 1 + fl and lo > 1 else "tie"
    if min(len(a), len(b)) < 4: w += "?"
    return w, ra, lo, hi
print("void", sum(r["void"] for r in rows), "of", len(rows))
for f in forms:
    for c, ks in times.items():
        for k in ks:
            out = []
            for p in pairs:
                x, y = p.split("/")
                a, b = kept(x, f, c, k), kept(y, f, c, k)
                w, ra, lo, hi = word(a, b)
                out.append(f"{p} {w} {ra:.3f} [{lo:.3f},{hi:.3f}] n{len(a)}/{len(b)}" if ra else f"{p} {w}")
            print(f, c, k, " | ".join(out))
