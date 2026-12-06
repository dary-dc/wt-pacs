import json, numpy as np
rows=[json.loads(l) for l in open("lte-trace-push-rerun.jsonl")]
def span(r):
    iw=r["arm"].split()[-1]; L=[json.loads(l) for l in open(f"keep/{r['seeds']}-r{r['round']}-iw{iw}.cc")]
    return L[-1]["t_us"]/1000-L[0]["t_us"]/1000
g={(r["seeds"],r["round"],r["arm"][-5:]):r for r in rows}
rng=np.random.default_rng(5)
for mode in ("fixed","varied"):
    d=np.array([span(g[(mode,i,"38400")])-span(g[(mode,i,"12000")]) for i in range(12)])
    bs=np.median(rng.choice(d,(10000,len(d))),axis=1)
    print(mode,"whole session (first to last cc sample), 38400-12000: %+.0f ms [%+.0f, %+.0f], 38400 sooner %d/12"%(np.median(d),*np.percentile(bs,[2.5,97.5]),(d<0).sum()))
