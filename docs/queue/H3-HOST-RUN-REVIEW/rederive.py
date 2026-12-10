import json, sys, random, statistics as st
def load(p):
    rows = [json.loads(l) for l in open(p)]
    out = {}
    for d in rows:
        if d["round"] == 0: continue
        out[(d["round"], d["arm"], d["cell"])] = d
    return rows, out
def get(o, r, arm, cell, key, f="ms"):
    d = o.get((r, arm, cell))
    if not d or key not in d or "void" in d[key]: return None
    return d[key][f]
def boot(x, seed=1, n=10000):
    rng = random.Random(seed); k = len(x)
    meds = sorted(st.median(rng.choices(x, k=k)) for _ in range(n))
    return st.median(x), meds[int(0.025*n)], meds[int(0.975*n)-1]
def ratios(o, num, den):
    rs = sorted({k[0] for k in o})
    x = []
    for r in rs:
        a, b = get(o, r, *num), get(o, r, *den)
        if a is not None and b is not None: x.append(a/b - 1)
    return x
for p in sys.argv[1:]:
    rows, o = load(p)
    voids = [d["check"] for d in rows if any(isinstance(v, dict) and "void" in v for v in d.values()) or "void" in d]
    rcv = [(d["arm"], d["cell"], d["rcvbufErrors"]) for d in rows if d["rcvbufErrors"]]
    print(p, "rows", len(rows), "void", voids, "rcvbuf rises", rcv)
    aa = {}
    for name, num, den in [("C1", ("WW","C1","C1f"), ("W","C1","C1f")), ("C2r", ("WW","C2","C2r"), ("W","C2","C2r")),
                           ("C2r0", ("WW","C2","C2r","frame0Ms"), ("W","C2","C2r","frame0Ms"))]:
        m, lo, hi = boot(ratios(o, num, den)); aa[name] = max(0.02, abs(lo), abs(hi)); print(f"  A/A {name:5} {m:+.1%} [{lo:+.1%}, {hi:+.1%}]")
    cells = [("C0", ("S","C0","C0"), ("W","C0","C0"), "C2r"), ("C1f", ("Sf","C1","C1f"), ("W","C1","C1f"), "C1"),
             ("C1e", ("Se","C1","C1e"), ("W","C1","C1f"), "C1"), ("C1x", ("Sf","C1","C1x"), ("W","C1","C1x"), "C2r"),
             ("C2r", ("Sr","C2","C2r"), ("W","C2","C2r"), "C2r"), ("C2r f0", ("Sr","C2","C2r","frame0Ms"), ("W","C2","C2r","frame0Ms"), "C2r0"),
             ("C2f", ("Sf","C2","C2f"), ("W","C2","C2r"), "C2r"), ("C2f f0", ("Sf","C2","C2f","frame0Ms"), ("W","C2","C2r","frame0Ms"), "C2r0"),
             ("C2a", ("Sr","C2","C2a"), ("W","C2","C2a"), "C2r")]
    for name, num, den, fl in cells:
        x = ratios(o, num, den); m, lo, hi = boot(x); f = aa[fl]
        v = "S better" if hi < -f else "worse" if lo > f else "tie" if lo >= -f and hi <= f else "not decided"
        print(f"  {name:7} n {len(x)} {m:+.1%} [{lo:+.1%}, {hi:+.1%}] m {f:.1%} {v}")
    for arm, cell, key in [("W","C2","C2r"),("Sr","C2","C2r"),("Sf","C2","C2f"),("W","C1","C1f"),("Sf","C1","C1f"),("Se","C1","C1e"),("W","C1","C1x"),("Sf","C1","C1x"),("W","C2","C2a"),("Sr","C2","C2a"),("W","C0","C0"),("S","C0","C0")]:
        v = [get(o, r, arm, cell, key) for r in range(1, 17)]; v=[a for a in v if a is not None]
        print(f"  median {arm:2} {key:4} {st.median(v):8.0f} ms  n {len(v)}")
