import json, os, sys, statistics as st
D = sys.argv[1]
rows = {(r["round"], r["arm"]): r for r in map(json.loads, open(os.path.join(D, "rows.jsonl")))}
M = lambda kb: kb / 1024
trans = {}; after_match = 0; rises = []; post = []; peakafter = {}
for (i, a), r in sorted(rows.items()):
    names = set(r["names"])
    S = [json.loads(l) for l in open(os.path.join(D, f"{i}-{a}", "samples.jsonl"))]
    v = json.load(open(os.path.join(D, f"{i}-{a}", "visit.json")))
    t1 = v["t1"]; fill = (v["result"].get("page") or {}).get("fillMs")
    tot = [(s["t"], sum(p["pss_kb"] for p in s["procs"] if p["name"] in names)) for s in S if s["procs"]]
    k = max(range(len(tot)), key=lambda j: tot[j][1])
    assert tot[k][1] == r["peak_kb"]
    # after_kb: which sample?
    idx = [j for j,(t,x) in enumerate(tot) if x == r["after_kb"]]
    dt = round(tot[k][0] - t1, 1)
    nxt = M(tot[k][1] - tot[k+1][1]) if k+1 < len(tot) else None
    pa = M(r["peak_kb"] - r["after_kb"])
    peakafter[(i,a)] = pa
    if a == "relay":
        rises += [M(b[1]-x[1]) for x, b in zip(tot, tot[1:])]
    print(i, a, "fill", fill, "peak-t1", dt, "drop_next", None if nxt is None else round(nxt), "peak-after", round(pa), "after@", [round(tot[j][0]-t1,1) for j in idx], "n", len(tot))
print("relay max rise between readings MiB", round(max(rises),1))
d = [M(rows[(i,"relay")]["after_kb"] - rows[(i,"own")]["after_kb"]) for i in range(1,8)]
print("after relay-own by round", [round(x,1) for x in d], "median", round(st.median(d),1))
dp = [M(rows[(i,"relay")]["peak_kb"] - rows[(i,"own")]["peak_kb"]) for i in range(1,8)]
print("peak relay-own by round", [round(x) for x in dp], "median", round(st.median(dp),1))
for nm, arm, f in (("1.5xchrome","chrome",1.5),("2.5xcompose","compose",2.5)):
    m = [M(f*rows[(i,arm)]["peak_kb"] - rows[(i,"relay")]["peak_kb"]) for i in range(1,8)]
    print(nm, "margin MiB by round", [round(x) for x in m], round(min(m)), round(max(m)))
