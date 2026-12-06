import json, statistics as st, sys
rows=[json.loads(l) for l in open("review.jsonl")]
out={}
for r in rows:
    if r["void"]: continue
    iw=r["arm"].split()[-1]
    L=[json.loads(l) for l in open(f"keep/{r['seeds']}-r{r['round']}-iw{iw}.cc")]
    tot=L[-1]["delivered"]
    # the push's end: first sample where delivered >= 4/5 of total
    k=next(i for i,c in enumerate(L) if c["delivered"]>=tot*0.78)
    c=L[k]
    # time of first sample, time window first exceeds 200k, srtt at ask
    t_exit=next((x["t_us"] for x in L if x["lost"]>0),None)
    out.setdefault((r["seeds"],iw),[]).append((c["window"],c["srtt_us"]/1000,c["in_flight"],(L[-1]["t_us"]-c["t_us"])/1000, r["ms"], r["lost"]))
for k,v in sorted(out.items()):
    print(k, "n",len(v)," med window@ask %d  srtt@ask %.0f ms  inflight@ask %d  ask tail ms %.0f  ms %.0f"%tuple(st.median(x[j] for x in v) for j in range(5)))
for k in [("varied","12000"),("varied","38400")]:
    nl=[x[4] for x in out[k] if x[5]==0]; print(k,"no-loss runs ms",nl)
