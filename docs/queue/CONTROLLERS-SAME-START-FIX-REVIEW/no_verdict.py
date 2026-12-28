"""The parent review's recompute.py with a pair floor: each cell's arms with no verdict (a pair under FLOOR shared rounds, nothing lost), losses per arm.
usage: no_verdict.py ROWS_DIR [--floor N]  (ROWS_DIR = lab/controllers-same-start/rows at 9e5fdd45a7; N defaults to 5)"""
import json, sys, statistics as st, collections, itertools
D=sys.argv[1].rstrip("/")+"/"
WITH_VOID="--with-void" in sys.argv
FLOOR=int(sys.argv[sys.argv.index("--floor")+1]) if "--floor" in sys.argv else 5
LINKS="ord deep w3d w4d wifi l01 l05 l1".split()
BAN={"B":"transport=initial_window=240000,congestion=bbr","BB":"transport=initial_window=240000,congestion=bbr-bound",
     "C":"transport=initial_window=240000,congestion=cubic-restart","C12":None}
rows=[json.loads(l) for lk in LINKS for l in open(D+lk+".jsonl")]
# banners
bb=collections.Counter((r["arm"],r["banner"]) for r in rows); print("banners:",dict(bb))
# void vs lateP99
vm=[(r["link"],r["arm"],r["cell"],r["round"],r.get("lateP99"),r["void"]) for r in rows if bool(r["void"])!=(r.get("lateP99") is None or r["lateP99"]>1)]
print("void != (lateP99>1):",vm[:5],len(vm))
voids=collections.Counter((r["link"],r["arm"]) for r in rows if r["void"]); print("voids",sum(voids.values()),dict(voids))
print("errors",sum(1 for r in rows if r.get("error")), "inexact",sum(1 for r in rows if (r.get("end") or {}).get("inexact")), "notshown",sum(1 for r in rows if not r.get("firstShown")),
      "pageErrors",sum(1 for r in rows if r.get("pageErrors")), "dials>1",sum(1 for r in rows if (r.get("dials") or 0)>1), "kernelDrops",sum(r.get("kernelDrops") or 0 for r in rows))
print("exact!=received", sum(1 for r in rows if r.get("end") and r["end"]["exact"]!=r["end"]["received"]))
print("received by cell", collections.Counter((r["cell"],(r.get("end") or {}).get("received")) for r in rows))
CAP=90000
def val(r,read):
    if read=="fill":
        f=(r.get("end") or {}).get("fill"); return f if isinstance(f,(int,float)) else CAP
    v=r.get(read)
    if read=="onTime": return v if v is not None else 0
    return v if v is not None else CAP
READS=[("open","firstMs","opening",1,.05,27),("open","fill","fill",1,.033,138),("jump","jumpMs","jump",1,.083,61),
("scroll","onTime","steady steps",0,0,1),("scroll","stopMs","steady stop",1,.083,61),("flick","onTime","fast steps",0,0,1),
("flick","stopMs","fast stop",1,.083,61),("pause","askMs","pause step",1,.055,27)]
by=collections.defaultdict(dict)
for r in rows:
    if (WITH_VOID or not r["void"]) and not r.get("error"): by[(r["link"],r["cell"],r["arm"])][r["round"]]=r
A=["B","BB","C","C12"]; nv={}; lost=collections.defaultdict(set); grid={}
out=[]
for lk in LINKS:
  for cell,read,lab,low,rel,ab in READS:
    med={a:st.median([val(r,read) for r in by[(lk,cell,a)].values()]) for a in A}
    losers=set(); short=set()
    for a,b in itertools.permutations(A,2):
        rs=sorted(set(by[(lk,cell,a)])&set(by[(lk,cell,b)]))
        if len(rs)<FLOOR or not rs: short|={a,b}; continue
        d=[(val(by[(lk,cell,a)][k],read)-val(by[(lk,cell,b)][k],read))*(1 if low else -1) for k in rs]
        w=sum(x>0 for x in d); m=st.median(d)
        bar=max(rel*abs(med[b]),ab)   # better arm = b
        if m>bar and w>=len(rs)-1: losers.add(a); out.append(f"{lk} {lab}: {a}<{b} {m:+.0f} {w}/{len(rs)}")
    for a in losers: lost[a].add((lk,lab))
    grid[(lk,lab)]=([a for a in A if a not in losers|short],med); nv[(lk,lab)]=sorted(short-losers)
for a in A: print(a,len(lost[a]),sum(1 for l,_ in lost[a] if l in("deep","w3d","w4d","wifi")))
for (lk,lab),(w,med) in grid.items(): print(lk,lab,",".join(w) if len(w)<4 else "tie"," ".join(f"{a}={med[a]:.0f}" for a in A))
print("\n".join(out))
print("no verdict:",sum(1 for v in nv.values() if v),"cells")
for k,v in nv.items():
    if v: print(" ",*k,",".join(v))
