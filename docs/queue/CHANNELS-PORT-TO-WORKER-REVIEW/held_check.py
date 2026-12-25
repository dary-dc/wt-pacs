import json,sys,statistics as st
for p in sys.argv[1:]:
    r=json.load(open(p)); plan=r["plan"]; n=plan["pings"]
    def off(ps):
        a=min((x for x in ps if x[0] is not None), key=lambda x:x[2]-x[0]); return a[1]-(a[0]+a[2])/2
    o=off(r["pings"][:n])
    sent={(b,s):t for b,s,t in r["sends"]}
    arr={}
    for b,s,t,l,e,v in r["page"]["arrivals"]: arr.setdefault(b,[]).append(t-o-sent[(b,s)])
    blocks=plan["blocks"]
    mainarms={"port-main","listener","eval-main"}
    # per held block of main arms: max latency; count blocks under 30 ms
    weak=[(b["block"],b["arm"],round(max(arr[b["block"]]),1)) for b in blocks if b["load"]=="held" and b["arm"] in mainarms and max(arr[b["block"]])<30]
    nheld=sum(1 for b in blocks if b["load"]=="held" and b["arm"] in mainarms)
    # per held cell (round,size): is the worker-arm block flanked by held-proof main block in same cell
    cells={}
    for b in blocks: cells.setdefault((b["round"],b["load"],b["size"]),[]).append(b)
    unproved=0
    for k,bs in cells.items():
        if k[1]!="held": continue
        if not any(b["arm"] in mainarms and max(arr[b["block"]])>=30 for b in bs): unproved+=1
    wk=[x for b in blocks if b["load"]=="held" and b["arm"] not in mainarms for x in arr[b["block"]]]
    print(p.split('/')[-1], "held main blocks", nheld, "with max<30ms:", weak, "held cells without a proof block:", unproved, "worker-arm held max %.1f"%max(wk))
    # mean held latency main arms (uniform 0-50 => 25)
    for a in sorted({b["arm"] for b in blocks}):
        for load in ("idle","held"):
            xs=[x for b in blocks if b["arm"]==a and b["load"]==load for x in arr[b["block"]]]
            print("  ",a,load,"mean %.1f max %.1f"%(st.mean(xs),max(xs)))
