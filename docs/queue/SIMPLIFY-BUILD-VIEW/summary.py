# Medians per arm and mode, and B over each other arm's median ratio with a 95 % bootstrap over rounds (paired by round).
import json, random, statistics as st, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
random.seed(1)
def med(v): return st.median(v) if v else None
for mode, keys in (("fill", ("fill", "first", "cine")), ("demand", ("first",))):
    for k in keys:
        by = {a: {r["round"]: r[k] for r in rows if r["arm"] == a and r["mode"] == mode and r[k] is not None} for a in "AWB"}
        line = f"{mode:6} {k:5} " + "  ".join(f"{a} {med(list(by[a].values()))} (n {len(by[a])})" for a in "AWB")
        for o in "AW":
            rs = sorted(set(by["B"]) & set(by[o]))
            if not rs: continue
            ratio = lambda s: med([by["B"][r] for r in s]) / med([by[o][r] for r in s])
            boots = sorted(ratio([random.choice(rs) for _ in rs]) for _ in range(2000))
            line += f"  B/{o} {ratio(rs):.3f} [{boots[50]:.3f}-{boots[1949]:.3f}]"
        print(line)
