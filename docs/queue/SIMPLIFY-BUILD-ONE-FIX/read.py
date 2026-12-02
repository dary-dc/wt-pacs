# Per round paired ratio (second arm / first arm of the pair), geometric mean, 95 % bootstrap over rounds (10 000 draws, seed 1).
import json, sys, math, random
rows = [json.loads(l) for l in open(sys.argv[1])]
def cell(view, pair, metric):
    by = {}
    for r in rows:
        if r["view"] == view and r["pair"] == pair and r[metric] is not None:
            by.setdefault(r["round"], {})[r["arm"]] = r[metric]
    a, b = pair[0], pair[1:]
    return [math.log(v[b] / v[a]) for v in by.values() if a in v and b in v]
random.seed(1)
for view, pair, name in [("page", "AB", "page, branch/tip"), ("worker", "AB", "worker, branch/tip"), ("page", "AA2", "page, A/A")]:
    for metric in ("fill", "first"):
        x = cell(view, pair, metric)
        if not x: continue
        m = lambda s: math.exp(sum(s) / len(s))
        boots = sorted(m(random.choices(x, k=len(x))) for _ in range(10000))
        print(f"{name:20s} {metric:5s} n={len(x):3d} ratio {m(x):.3f} [{boots[250]:.3f}, {boots[9749]:.3f}]")
