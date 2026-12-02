"""FIT-SWITCH-FIX's rows summarised: per round the paired ratio of each arm to A (and level to view), medians with the
interquartile range of the ratios. python3 summary.py ab-rows.jsonl level-rows.jsonl"""
import json, statistics, sys

def q(xs):
    xs = sorted(xs)
    k = statistics.quantiles(xs, n=4) if len(xs) > 1 else [xs[0]] * 3
    return f"×{statistics.median(xs):.3f} [{k[0]:.3f}–{k[2]:.3f}] n={len(xs)}"

ab = [json.loads(l) for l in open(sys.argv[1])]
for metric in ("navFirstMs", "navFillMs", "fillMs"):
    by = {}
    for r in ab:
        by.setdefault(r["round"], {})[r["arm"]] = r[metric]
    rounds = [v for v in by.values() if all(v.get(a) for a in ("A", "A2", "B"))]
    med = {a: statistics.median(v[a] for v in rounds) for a in ("A", "A2", "B")}
    print(f"default view {metric}: medians A {med['A']:.0f} A2 {med['A2']:.0f} B {med['B']:.0f} ms; A2/A {q([v['A2'] / v['A'] for v in rounds])}; B/A {q([v['B'] / v['A'] for v in rounds])}")
if len(sys.argv) > 2:
    lv = [json.loads(l) for l in open(sys.argv[2])]
    for link in sorted({r["link"] for r in lv}):
        for metric in ("navFirstMs", "navFillMs"):
            by = {}
            for r in lv:
                if r["link"] == link:
                    by.setdefault(r["round"], {})[r["arm"]] = r[metric]
            rounds = [v for v in by.values() if v.get("view") and v.get("level")]
            print(f"{link} dbts_b1 {metric}: view {statistics.median(v['view'] for v in rounds):.0f} → level {statistics.median(v['level'] for v in rounds):.0f} ms, level/view {q([v['level'] / v['view'] for v in rounds])}")
