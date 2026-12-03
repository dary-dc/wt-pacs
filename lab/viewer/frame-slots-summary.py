# python3 lab/viewer/frame-slots-summary.py lab/viewer/rows/frame-slots.jsonl — docs/client/evidence/frame-slots.md §5's numbers.
import json, statistics, sys
from collections import defaultdict

rows = [json.loads(l) for l in open(sys.argv[1])]
med = statistics.median
by = defaultdict(list)
for r in rows:
    by[(r["cell"], r["arm"])].append(r)
arms = ["release", "transfer", "slots", "slots-aa"]
rng = lambda xs: f"{med(xs):.0f} [{min(xs):.0f}-{max(xs):.0f}]"
print("errors:", sum(bool(r["error"]) for r in rows), "rows:", len(rows), "rounds:", len({r["round"] for r in rows}))
for cell in ["cine-past", "cine-whole"]:
    print(f"\n{cell}: fill ms | at fill end MiB | peak in cine | after | after gc | decodes after fill")
    for a in arms:
        rs = by[(cell, a)]
        ph = lambda r, p: [x for x in r["samples"] if x["phase"] == p]
        fill_end = [ph(r, "filled")[0]["mib"] for r in rs]
        peak = [max(x["mib"] for x in ph(r, "cine")) for r in rs]
        after = [ph(r, "after")[0]["mib"] for r in rs]
        gc = [ph(r, "gc")[0]["mib"] for r in rs]
        dec = [ph(r, "gc")[0]["decoded"] - ph(r, "filled")[0]["decoded"] for r in rs]
        print(f"  {a:9} {rng([r['fillMs'] for r in rs])} | {rng(fill_end)} | {rng(peak)} | {rng(after)} | {rng(gc)} | {rng(dec)}")
print("\nscroll: fill ms | forward wait ms | live share")
for a in arms:
    rs = by[("scroll", a)]
    t = [r["trace"] for r in rs if r.get("trace")]
    print(f"  {a:9} {rng([r['fillMs'] for r in rs])} | {rng([x['forwardMs'] for x in t]) if t else '-'} | {rng([x['live'] for x in t]) if t else '-'}")
print("\nper-round fill ratios, median [range]:")
for cell in ["cine-past", "cine-whole", "scroll"]:
    rounds = sorted({r["round"] for r in rows if r["cell"] == cell})
    f = {a: {r["round"]: r["fillMs"] for r in by[(cell, a)]} for a in arms}
    for num, den in [("slots", "transfer"), ("slots", "release"), ("transfer", "release"), ("slots-aa", "slots")]:
        q = [f[num][k] / f[den][k] for k in rounds if k in f[num] and k in f[den]]
        print(f"  {cell:10} {num}/{den}: {med(q):.2f} [{min(q):.2f}-{max(q):.2f}], faster in {sum(x < 1 for x in q)} of {len(q)}")
