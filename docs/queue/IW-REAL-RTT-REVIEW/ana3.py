import json, statistics as st, bisect
tr=[int(l) for l in open("/home/user/cp/lab/.traces/Verizon-LTE-short.down") if l.strip()]
def kbit(t0,t1):  # delivery opportunities (1500 B each) in [t0,t1) ms
    n=bisect.bisect_left(tr,t1)-bisect.bisect_left(tr,t0); return n*1500*8/(t1-t0)
rows=[json.loads(l) for l in open("review.jsonl")]
res={}
for r in rows:
    if r["void"]: continue
    iw=r["arm"].split()[-1]
    L=[json.loads(l) for l in open(f"keep/{r['seeds']}-r{r['round']}-iw{iw}.cc")]
    tot=L[-1]["delivered"]; c=next(x for x in L if x["delivered"]>=tot*0.78)
    t=c["t_us"]/1000; end=L[-1]["t_us"]/1000
    res.setdefault(iw,[]).append((t,end,kbit(t-200,t),kbit(t,t+250)))
for iw,v in res.items():
    print(iw,"n",len(v),"ask at ms (server clock) med %.0f  end %.0f  trace rate before ask %.0f kbit/s, during ask %.0f kbit/s"%tuple(st.median(x[j] for x in v) for j in range(4)))
print("trace first 1.5 s, kbit/s per 100 ms:",[round(kbit(a,a+100)/1000) for a in range(0,1500,100)])
