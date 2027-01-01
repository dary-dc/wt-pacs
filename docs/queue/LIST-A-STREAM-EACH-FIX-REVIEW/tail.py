import json, sys
from math import comb
from collections import defaultdict
ONE_WAY = {"c725": 13, "r40": 20, "r150": 75}
def fisher_greater(a, n1, b, n2):
    k, n = a + b, n1 + n2
    return sum(comb(n1, i) * comb(n2, k - i) for i in range(a, min(k, n1) + 1)) / comb(n, k)
rows = [json.loads(l) for l in open(sys.argv[1])]
arm = {"D": "L", "DS": "S", "TS": "A"}
cells = defaultdict(list)
seeds = defaultdict(set)
for r in rows:
    wants = [u for u in r["up"] if u[2] == "want"]
    w_t, _, _, f = wants[-1]
    reads = [t for t, first in r["listsRead"] if first == f and t >= w_t]
    late = (reads[0] - w_t - ONE_WAY[r["link"]]) if reads else None
    stop = r["steps"][-1]
    loss = r["loss"].split("--loss ")[1].split()[0]
    seeds[(r["round"], loss)].add((r["seed"], arm[r["arm"]]))
    cells[(loss, arm[r["arm"]])].append((stop, late, r["round"], r["seed"], len(r["shown"]), r["events"]["step"]))
for k in sorted(cells):
    v = cells[k]
    stops = sorted(s for s, *_ in v)
    held = [l for _, l, *_ in v if l is None or l > 30]
    fl = [s for s, *_ in v if s > 502]
    q = lambda p: stops[min(len(stops) - 1, int(p * len(stops)))]
    print(k, "n", len(v), "held", len(held), "holds", sorted(held, key=lambda x: (x is None, x)), "frame-late", len(fl), sorted(fl),
          "stop p50/p90/max", q(0.5), q(0.9), stops[-1], "no-read", sum(l is None for _, l, *_ in v))
same_seed = all(len({s for s, _ in v}) == 1 and len(v) == 2 for v in seeds.values())
all_seeds = [s for v in seeds.values() for s, _ in v]
print("rounds x loss", len(seeds), "both arms same seed in each:", same_seed, "distinct seeds", len(set(all_seeds)))
for a_arm in ("L", "S"):
    pass
L = cells[("1", "L")] + cells[("3", "L")]; S = cells[("1", "S")] + cells[("3", "S")]
fl = lambda v: sum(s > 502 for s, *_ in v)
hd = lambda v: sum(l is None or l > 30 for _, l, *_ in v)
print("pooled frame-late L", fl(L), "/", len(L), "S", fl(S), "/", len(S), "p", round(fisher_greater(fl(L), len(L), fl(S), len(S)), 3))
print("pooled held L", hd(L), "/", len(L), "S", hd(S), "/", len(S), "p", round(fisher_greater(hd(L), len(L), hd(S), len(S)), 3))
