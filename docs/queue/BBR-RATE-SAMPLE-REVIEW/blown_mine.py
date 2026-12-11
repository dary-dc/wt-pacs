import json, sys, statistics as st, random
from math import comb
LINK={"LOSS":2.5e6,"DEEP18":2.25e6,"JIT":2.5e6}
rows=[json.loads(l) for l in open(sys.argv[1])]
print(len(rows),"rows; void",sum(r.get("void") for r in rows),"errors",sum(1 for r in rows if r.get("error")))
blown=lambda r:(r["server"] or {}).get("lost_bytes",0)>1e6
def fisher_fewer(a,n,b,m):  # P(X<=a) hypergeometric, X=blown in arm among n, total a+b over n+m
    K=a+b;N=n+m
    return sum(comb(K,k)*comb(N-K,n-k) for k in range(0,a+1))/comb(N,n)
for f in LINK:
    by={a:[r for r in rows if r["form"]==f and r["label"]==a] for a in ("AB","AA","AR","R","C")}
    nb={a:sum(map(blown,v)) for a,v in by.items()}
    ref=nb["AB"]+nb["AA"]
    print(f, {a:f"{nb[a]}/{len(by[a])}" for a in nb}, "AR fewer p=%.4f"%fisher_fewer(nb["AR"],20,ref,40))
print("\n== every blown visit and every visit whose estimate topped 2x link (all arms)")
for r in rows:
    t=r["trace"][0] if r.get("trace") else {}
    lk=LINK[r["form"]]; em=(t.get("estMax") or 0)/lk
    if blown(r) or em>2:
        print(f'{r["label"]:2} {r["form"]:6} {r["cell"]:2} rd{r["round"]} void={r["void"]!s:5} lostMB={r["server"]["lost_bytes"]/1e6:6.2f} est/link={em:5.2f} over2xMs={t.get("over2xMs")} first2x={t.get("firstOver2xMs")} taken/link={(t.get("takenMax") or 0)/lk:5.2f} decr={t.get("decreases")} conns={len(r["trace"])}')
