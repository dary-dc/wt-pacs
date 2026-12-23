import json,gzip,statistics as st,sys,os
from math import comb
D=sys.argv[1]
def rows(p): return [json.loads(l) for l in open(p) if l.strip()]
for run in ("1","2"):
    R=rows(f"{D}/rows/1000-40-run-{run}.jsonl")
    print("run",run,"n",len(R),"keys",sorted(k for k in R[0] if k not in("banner","switches","counters","cpu")))
    for arm in sorted({r["arm"] for r in R}):
        f0=[r["F0"] for r in R if r["arm"]==arm]
        sl=[x for x in f0 if x>=350]; fa=[x for x in f0 if x<350]
        Fp=[(r["F0"]>=350,r.get("F")) for r in R if r["arm"]==arm and r["kind"]=="plain"]
        print(f" {arm} n={len(f0)} slow={len(sl)} medfast={st.median(fa) if fa else None:.0f} medslow={st.median(sl) if sl else 0:.0f}",
              "plainF fast",sorted(round(F) for s,F in Fp if not s and F),"slow",sorted(round(F) for s,F in Fp if s and F))
    # order check
    print(" order:", [(r["round"],r["arm"],r["kind"]) for r in R][:8], "seeds",{r["seed"] for r in R},"pages",{r["page"] for r in R})
# fisher two-sided 16/20 vs 11/20
a,b,c,d=16,4,11,9
n=a+b+c+d; r1=a+b; c1=a+c
def p(x): return comb(r1,x)*comb(n-r1,c1-x)/comb(n,c1)
p0=p(a); print("fisher two-sided", round(sum(p(x) for x in range(max(0,c1-(n-r1)),min(r1,c1)+1) if p(x)<=p0*(1+1e-9)),3))
# ProbeRtt reading on run-2 WT traces
R=[r for r in rows(f"{D}/rows/1000-40-run-2.jsonl") if r["arm"]=="WT"]
for r in R:
    f=f"{D}/rows/trace/1000-40-2-r{r['round']}-WT-{r['kind']}.cc.jsonl.gz"
    cc=[json.loads(l) for l in gzip.open(f,'rt') if l.strip()]
    fb=r["start"]["server"]
    a0=fb.get("atFrame0") or {}
    t0=(a0.get("t") or 0)
    # ProbeRtt intervals (t_us)
    pr=[x["t_us"] for x in cc if x["mode"]=="ProbeRtt"]
    small=fb["smallWindowMsBeforeFrame0"]
    # time in ProbeRtt among small-window time
    to=[x for x in cc if x["delivered"]>=20000 and x["delivered"]<= (a0.get("delivered") or 1e18)]
    sp=sum(b_["t_us"]-a_["t_us"] for a_,b_ in zip(to,to[1:]) if a_["window"]<1e6 and a_["mode"]=="ProbeRtt")
    snp=sum(b_["t_us"]-a_["t_us"] for a_,b_ in zip(to,to[1:]) if a_["window"]<1e6 and a_["mode"]!="ProbeRtt")
    modes=[]
    for x in cc:
        if not modes or modes[-1][0]!=x["mode"]: modes.append((x["mode"],round(x["t_us"]/1e3)))
    w2=[x["window"] for x in cc if x["mode"]=="ProbeRtt"][:4]
    print(f"r{r['round']} {r['kind']:5} F0={r['F0']:.0f} {'SLOW' if r['F0']>=350 else 'fast'} small={small} inPRT={sp/1e3:.0f} notPRT={snp/1e3:.0f} modes={modes[:5]} prtW={w2}")
