import json, re, sys, statistics as st
from collections import defaultdict
V = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
L = [json.loads(l) for l in open(sys.argv[2]) if l.strip()]
med = st.median
DR = re.compile(r"at_ms=(\d+) cause=(\w+) least_ms=([\d.]+) rate_mbit_s=([\d.e-]+) read_least_ms=([\d.]+) verdict=\"([\w-]+)\"")
def drains(r): return [m.groups() for m in map(DR.search, r["drain"]) if m]
def letgo(r): return [int(d[0])/1000 for d in drains(r) if d[5]=="let-go"]
def rng(xs): return "%.3f (%.3f-%.3f) n%d" % (med(xs), min(xs), max(xs), len(xs)) if xs else "none"
# viewer
out = [r for r in V if r.get("void") or r.get("error")]
print("viewer rows", len(V), "out", [(r["round"], r["link"], r["arm"]) for r in out])
K = [r for r in V if not (r.get("void") or r.get("error"))]
def need(r): return r["total"] + (1 if r["cell"]=="J" else 0)
def sn(r): a=r["arrivals"]; return r["link_tally"]["sentBytes"]/(need(r)*a["bytes"]/a["frames"])
def lossp(r):
    t=r["link_tally"]; d=t["lost"]+t["overflowed"]+t["codel"]; return 100*d/(t["delivered"]+d)
by = defaultdict(dict)
for r in K: by[(r["link"], r["round"])][r["arm"]] = r
links = sorted({r["link"] for r in K})
for link in links:
    for arm in ["C","B","Q2","Q3"]:
        rs=[r for r in K if r["link"]==link and r["arm"]==arm]
        f=lambda k: "%.0f"%med([r[k] for r in rs]) if rs and rs[0].get(k) is not None else "-"
        print(link, arm, len(rs), "jump", f("jumpMs"), "fill", f("fillMs"), "pause", f("afterPauseMs"),
              "s/n %.3f"%med([sn(r) for r in rs]), "loss %.2f"%med([lossp(r) for r in rs]),
              "q50 %.0f"%med([r["link_tally"]["queueP50Ms"] for r in rs]),
              "letgo %d/%d"%(sum(1 for r in rs if letgo(r)), len(rs)))
    for arm in ["Q2","Q3"]:
        for k in ["jumpMs","fillMs","afterPauseMs"]:
            xs=[a[arm][k]/a["C"][k] for (l,_),a in by.items() if l==link and "C" in a and arm in a and a["C"].get(k)]
            if xs: print("   ", arm, k, "/C", rng(xs))
# long
def mean_after(w): k=[m for e,m in w if e-0.25>=2-1e-3]; return sum(k)/len(k)
lb = defaultdict(dict)
for r in L: lb[(r["cell"], r["round"])][r["arm"]] = r
print("long rows", len(L), "void", [(r["round"],r["cell"],r["arm"]) for r in L if r["void"]])
for cell in sorted({r["cell"] for r in L}):
    for arm in ["cubic-restart","cubic-bdp2","cubic-bdp3"]:
        rs=[r for r in L if r["cell"]==cell and r["arm"]==arm]
        own=[mean_after(r["windows_mbit"]) for r in rs]
        print(cell, arm, "mean(own windows) %.2f"%med(own), "field %.2f"%med([r["mean_mbit_after_2s"] for r in rs]),
              "q50 %.1f"%med([r["sojourn_p50_ms"] for r in rs]), "q99 %.0f"%med([r["sojourn_p99_ms"] for r in rs]),
              "letgo %d/%d"%(sum(1 for r in rs if letgo(r)),len(rs)), "at", sorted(x for r in rs for x in letgo(r)[:1]))
    for arm in ["cubic-bdp2","cubic-bdp3"]:
        xs=[a[arm]["mean_mbit_after_2s"]/a["cubic-restart"]["mean_mbit_after_2s"] for (c,_),a in sorted(lb.items()) if c==cell]
        print("   ", arm, "rate/C", rng(xs))
        if cell.startswith("NB"):
            def share(r): o=mean_after(r["windows_mbit"]); t=mean_after(r["neighbour_windows_mbit"]); return 100*o/(o+t)
            d=[round(share(a[arm])-share(a["cubic-restart"]),1) for (c,_),a in sorted(lb.items()) if c==cell]
            print("    share - C share (own windows)", d, "C shares", [round(share(a["cubic-restart"]),1) for (c,_),a in sorted(lb.items()) if c==cell], "arm", [round(share(a[arm]),1) for (c,_),a in sorted(lb.items()) if c==cell])
        if cell=="STEP-RTT":
            rec=[]
            for (c,_),a in sorted(lb.items()):
                if c!=cell: continue
                r=a[arm]; t=next((round(e-0.25-10,2) for e,m in r["windows_mbit"] if e-0.25>=10-1e-3 and m>=27), None)
                rec.append((t, [x for x in letgo(r)]))
            print("    recovery, let-go", rec)
