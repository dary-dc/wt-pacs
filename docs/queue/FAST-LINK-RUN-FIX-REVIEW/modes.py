import json,sys,statistics as st
for cell in ("1000-40","300-40"):
    rows=[json.loads(l) for l in open(f"lab/fast-link/rows/{cell}-run-1.jsonl")]
    plain=[r for r in rows if r["kind"]=="plain"]
    ws=st.median(r["F"] for r in plain if r["arm"]=="WS")
    print(cell, "WS median", ws)
    for arm in ("WT","WTp","H3","H2","WS"):
        a=[r for r in plain if r["arm"].replace("′","p").replace("'","p")==arm]
        for mode,sel in (("fast",lambda r:r["F0"]<300),("slow",lambda r:r["F0"]>=300)):
            m=[r for r in a if sel(r)]
            if not m: print(f"  {arm} {mode} 0"); continue
            F=[r["F"] for r in m]; F0=[r["F0"] for r in m]; R=[r["F"]-r["F0"] for r in m]
            d=[sum(c["dropped"] for c in r["counters"]["server->client"] if c["qdisc"]=="tbf") for r in m]
            print(f"  {arm} {mode} n={len(m)} F={st.median(F):.0f} ({min(F):.0f}-{max(F):.0f}) /WS={st.median(F)/ws:.2f} F0={st.median(F0):.0f} rest={st.median(R):.0f} drops={st.median(d):.0f} rounds={[r['round'] for r in m]}")
