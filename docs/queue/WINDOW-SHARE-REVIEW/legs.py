import json, sys, statistics as st
from collections import defaultdict
rows=[json.loads(l) for l in open(sys.argv[1])]
legs=defaultdict(list); first=defaultdict(list)
for r in rows:
    if r["void"]: continue
    key=(r["id"][-2:],r["cell"],r["label"])
    first[key].append(r["firstShown"])
    prev=0; d=0; k=-1; sums=[]
    for i,w in zip(r["path"],r["steps"]):
        s=(i>prev)-(i<prev); prev=i
        if s!=d: sums.append(0); d=s
        sums[-1]+=w
    for j,v in enumerate(sums): legs[key+(j,)].append(v)
print("voids",sum(r["void"] for r in rows),"rows",len(rows))
cells=sorted({k[:2] for k in legs})
for g,c in cells:
    nl=max(k[3] for k in legs if k[:2]==(g,c))+1
    for j in range(nl):
        m={a:st.median(legs[(g,c,a,j)]) for a in ("P","AA","B")}
        n={a:len(legs[(g,c,a,j)]) for a in ("P","AA","B")}
        aa=abs(m["AA"]/m["P"]-1); lim=1+max(.10,aa); r=m["B"]/m["P"]
        flag="WORSE" if r>lim and m["B"]-m["P"]>30 else ""
        print(f"{g} {c:4} leg{j} n{n['B']} P {m['P']:7.0f} AA {m['AA']:7.0f} B {m['B']:7.0f} B/P {r:5.3f} lim {lim:5.3f} {flag}")
    m={a:st.median(first[(g,c,a)]) for a in ("P","AA","B")}
    aa=abs(m["AA"]/m["P"]-1); r=m["B"]/m["P"]; lim=1+max(.05,aa)
    print(f"{g} {c:4} first P {m['P']:.0f} AA {m['AA']:.0f} B {m['B']:.0f} B/P {r:.3f} lim {lim:.3f}", "WORSE" if r>lim and m["B"]-m["P"]>30 else "")
