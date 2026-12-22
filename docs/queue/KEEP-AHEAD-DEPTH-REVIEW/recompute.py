"""Independent recompute of keep-ahead-depth rows: medians per cell/arm, slow-mode counts, fast-mode medians, Fisher."""
import json, sys, statistics as st
from math import comb
def load(p): return [json.loads(l) for l in open(p) if l.strip()]
def wait(r): return r["steps"][-1] if r["cell"] in ("JUMP","RETURN") else sum(r["steps"])
SLOW=900
for p in sys.argv[1:]:
    rows=load(p); kept=[r for r in rows if not r["void"] and not r.get("error")]
    print(p, "rows",len(rows),"kept",len(kept),"void",[ (r["round"],r["label"],r["cell"]) for r in rows if r["void"]], "rounds", sorted({r["round"] for r in rows}))
    arms=[];[arms.append(r["label"]) for r in rows if r["label"] not in arms]
    cells=[];[cells.append(r["cell"]) for r in rows if r["cell"] not in cells]
    for c in cells:
        out=[]
        for a in arms:
            g=[r for r in kept if r["cell"]==c and r["label"]==a]
            if not g: continue
            w=st.median(wait(r) for r in g); mb=st.median(r["arrivals"]["bytes"]/1e6 for r in g)
            s=f"{a}:n{len(g)} {w:.0f}ms {mb:.1f}MB"
            if c=="JUMP":
                ws=[wait(r) for r in g]; slow=[x for x in ws if x>=SLOW]; fast=[x for x in ws if x<SLOW]
                s+=f" slow{len(slow)} fastmed{st.median(fast):.0f}" if fast else f" slow{len(slow)}"
            out.append(s)
        print(" ",c," | ".join(out))
    # step counts per cell
    for c in cells:
        print("  steps",c,sorted({len(r["steps"]) for r in rows if r["cell"]==c}))
    j=[(r["label"],wait(r)) for r in kept if r["cell"]=="JUMP"]
    print("  JUMP all waits sorted:",sorted(x for _,x in j))
