"""chance.py frame.json: how often summary.mjs's --aa rule calls a cell resolved when the arms are the same build.
Null 1: cabi and parA exchangeable within a round (all 2^10 swaps). Null 2: par, parA, cabi exchangeable within a round (20 000 draws)."""
import json, sys, random, statistics, itertools
rows = json.load(open(sys.argv[1]))
med = statistics.median
cells = {}
for r in rows:
    cells.setdefault((r["set"], r["throttle"]), {}).setdefault(r["round"], {})[r["variant"].split("-")[1]] = med(r["ms"])
def call(rounds, ref, aa, test):
    band = sorted(r[aa] / r[ref] for r in rounds)[1:-1]
    m = med(r[test] / r[ref] for r in rounds)
    return "slow" if m > band[-1] else "fast" if m < band[0] else ""
random.seed(1)
tot = {"n1slow": 0, "n1any": 0, "n2slow": 0, "n2any": 0}
for key in sorted(cells):
    rounds = [cells[key][k] for k in sorted(cells[key])]
    obs = call(rounds, "par", "parA", "cabi")
    s1 = a1 = 0
    for flips in itertools.product([0, 1], repeat=len(rounds)):
        rr = [dict(r, parA=r["cabi"], cabi=r["parA"]) if f else r for r, f in zip(rounds, flips)]
        c = call(rr, "par", "parA", "cabi"); s1 += c == "slow"; a1 += c != ""
    N = 20000; s2 = a2 = 0
    for _ in range(N):
        rr = []
        for r in rounds:
            v = [r["par"], r["parA"], r["cabi"]]; random.shuffle(v); rr.append(dict(par=v[0], parA=v[1], cabi=v[2]))
        c = call(rr, "par", "parA", "cabi"); s2 += c == "slow"; a2 += c != ""
    p = [s1 / 1024, a1 / 1024, s2 / N, a2 / N]
    for k, v in zip(tot, p): tot[k] += v
    print(f"{key[0]} {key[1]}x observed {obs or 'within'}; P(slow) {p[0]:.3f} / {p[2]:.3f}; P(either) {p[1]:.3f} / {p[3]:.3f}")
print("expected resolved cells of 12 under null 1 / null 2: slow %.2f / %.2f, either side %.2f / %.2f" % (tot["n1slow"], tot["n2slow"], tot["n1any"], tot["n2any"]))
