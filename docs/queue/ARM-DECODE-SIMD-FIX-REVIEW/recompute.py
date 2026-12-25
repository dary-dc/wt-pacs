import sys, csv, statistics as st
from collections import defaultdict
for d in sys.argv[1:]:
    t = defaultdict(list)
    for r in csv.DictReader(open(d+"/rows.tsv"), delimiter="\t"):
        if r["pass"] != "0":
            t[(r["round"], r["variant"], r["set"], r["frame"])].append(float(r["us"]))
    agg = defaultdict(list)
    for (rd, v, s, f), us in t.items():
        agg[(rd, v, s)].append(st.median(us))
    ms = {k: sum(v)/len(v) for k, v in agg.items()}
    rounds = sorted({k[0] for k in ms}); sets = sorted({k[2] for k in ms})
    print(d.replace("lab/arm-decode/raw/",""), len(rounds), "rounds")
    for s in sets:
        def R(x, y):
            v = [ms[(r, x, s)]/ms[(r, y, s)] for r in rounds]; return st.median(v), min(v), max(v)
        ab, cb, ca, aa = R("a1","b"), R("c","b"), R("c","a1"), R("a2","a1")
        dist = ab[1] > aa[2] or ab[2] < aa[1]
        cad = ca[1] > aa[2] or ca[2] < aa[1]
        f = lambda t: f"{t[0]:.4f}[{t[1]:.4f}-{t[2]:.4f}]"
        print(f"  {s:18} a/b {f(ab)} dist={dist}  c/b {f(cb)}  c/a1 {f(ca)} dist={cad}  AA {f(aa)}")
