import json, statistics as st, numpy as np, os, sys
rows=[json.loads(l) for l in open(sys.argv[1])]; keep=sys.argv[2]
rng=np.random.default_rng(3)
def cc(mode,i,iw):
    p=f"{keep}/{mode}-r{i}-iw{iw}.cc"; L=[json.loads(l) for l in open(p)]
    return L
for mode in ("fixed","varied"):
    g={(r["round"],r["arm"]):r for r in rows if r["seeds"]==mode}
    a=[];b=[];d=[];lo={};
    for i in range(12):
        x,y=g[(i,"push iw 12000")],g[(i,"push iw 38400")]
        if not x["void"] and not y["void"]: d.append(y["ms"]-x["ms"])
    for arm in ("push iw 12000","push iw 38400"):
        ok=[r for r in g.values() if r["arm"]==arm and not r["void"]]
        iw=arm.split()[-1]
        peak=[max(c["srtt_us"] for c in cc(mode,r["round"],iw) if c["srtt_us"]!=333000)/1000 for r in ok]
        lost=[r["lost"] for r in ok]
        print(mode,arm,"n",len(ok),"void",sum(r["void"] for r in g.values() if r["arm"]==arm),"med ms %.1f"%st.median(r["ms"] for r in ok),
              "lost/sess %.2f"%np.mean(lost),"peak srtt ms med %.0f"%st.median(peak))
    d=np.array(d); bs=np.median(rng.choice(d,(10000,len(d))),axis=1)
    print(mode,"paired 38400-12000: %+.1f [%+.1f, %+.1f] wins(38400 faster) %d/%d"%(np.median(d),*np.percentile(bs,[2.5,97.5]),(d<0).sum(),len(d)))
# split varied by loss
v=[r for r in rows if r["seeds"]=="varied"]
print("varied seeds lost per run:",[(r["seed"],r["arm"][-5:],r["lost"]) for r in v if r["lost"]])
