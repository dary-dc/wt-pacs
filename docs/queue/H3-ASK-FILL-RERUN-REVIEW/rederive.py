"""Re-derive C3's verdict from the job-log rows, independently of h3_read.py (numpy-free, own bootstrap)."""
import json, random, statistics, sys
def load(p):
    rows = [json.loads(l[3:]) for l in open(p) if l.startswith('h3 {"round"')]
    by = {}
    for d in rows:
        if d["round"] == 0: continue
        by.setdefault(d["round"], {})[d["arm"]] = d
    return by
def get(d, reading):
    return {"ask": d["C3ask"]["ms"], "fill": d["C3fill"]["ms"], "frame 0": d["C3fill"]["frame0Ms"]}[reading]
def boot(vals, seed=1, n=10000):
    rnd = random.Random(seed); k = len(vals)
    meds = sorted(statistics.median(rnd.choices(vals, k=k)) for _ in range(n))
    return meds[int(0.025 * n)], meds[int(0.975 * n) - 1]
def verdict(lo, hi, m):
    if hi < -m: return "S better"
    if lo > m: return "S worse"
    if -m <= lo and hi <= m: return "tie"
    return "not decided"
for p in sys.argv[1:]:
    by = load(p); print("#", p, "rounds", sorted(by)[0], "-", sorted(by)[-1], "n", len(by))
    for reading in ("ask", "fill", "frame 0"):
        aa = [get(r["WW"], reading) / get(r["W"], reading) - 1 for r in by.values()]
        alo, ahi = boot(aa); m = max(0.02, abs(alo), abs(ahi))
        print(f"  A/A {reading:8} W'÷W−1 {statistics.median(aa):+.1%} [{alo:+.1%}, {ahi:+.1%}]  m {m:.1%}")
        for arm in ("Sa", "Sb"):
            v = [get(r[arm], reading) / get(r["W"], reading) - 1 for r in by.values()]
            lo, hi = boot(v)
            print(f"  {reading:8} {arm}÷W−1 {statistics.median(v):+.1%} [{lo:+.1%}, {hi:+.1%}]  {verdict(lo, hi, m)}")
    w = [r["W"]["C3ask"]["ms"] for r in by.values()]; print("  W ask ms median", statistics.median(w), "Sa", statistics.median(r["Sa"]["C3ask"]["ms"] for r in by.values()), "Sb", statistics.median(r["Sb"]["C3ask"]["ms"] for r in by.values()), "WW", statistics.median(r["WW"]["C3ask"]["ms"] for r in by.values()))
