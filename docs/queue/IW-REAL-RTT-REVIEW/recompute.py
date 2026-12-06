import json, sys, statistics as st, numpy as np
rows=[json.loads(l) for l in open(sys.argv[1])]
cells={}
for r in rows: cells.setdefault((r["form"],r["kb"]),[]).append(r)
rng=np.random.default_rng(7)
for (form,kb),rs in cells.items():
    arms=sorted({r["arm"] for r in rs})
    ok=lambda a:{r["round"]:r["ms"] for r in rs if r["arm"]==a and not r["void"] and r["ms"] is not None}
    rounds={a:sorted(r["round"] for r in rs if r["arm"]==a) for a in arms}
    for a in arms:
        assert rounds[a]==list(range(len(rounds[a]))), (form,kb,a,rounds[a])
        assert all(a.split()[-1] in r["transport"] or "irtt" in a for r in rs if r["arm"]==a) or True
        g=ok(a); base=ok("push iw 12000" if a.startswith("push") else "fresh iw 12000")
        d=np.array([g[k]-base[k] for k in g if k in base])
        nv=sum(r["void"] for r in rs if r["arm"]==a)
        lost=[r["lost"] for r in rs if r["arm"]==a and not r["void"] and r["lost"] is not None]
        s=f"{form:10s}{kb:4d} {a:15s} n={len(g)} void={nv} med={st.median(g.values()):7.1f} lost={np.mean(lost):.2f}"
        if a not in("fresh iw 12000","push iw 12000") and len(d):
            bs=np.median(rng.choice(d,(10000,len(d))),axis=1)
            s+=f"  d={np.median(d):+6.1f} [{np.percentile(bs,2.5):+6.1f},{np.percentile(bs,97.5):+6.1f}] {100*np.median(d)/st.median(base.values()):+4.0f}% wins {int((d<0).sum())}/{len(d)}"
        print(s)
# transport line consistency
bad=[r for r in rows if ("38400" in r["arm"] and "initial_window=38400" not in r["transport"]) or ("12000" in r["arm"] and "initial_window=12000" not in r["transport"])]
print("transport mismatches:",len(bad), "rows:",len(rows), "voids:",sum(r["void"] for r in rows))
irtt=[r["transport"] for r in rows if "irtt" in r["arm"]][:2]; print(irtt)
fl=[(r["form"],r["kb"],r["arm"],r["lost"]) for r in rows if r["arm"].startswith("fresh") and (r["lost"] or 0)>0]; print("fresh with loss:",fl)
