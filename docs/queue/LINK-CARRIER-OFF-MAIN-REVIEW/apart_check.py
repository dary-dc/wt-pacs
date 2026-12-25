import json, sys, os, collections, statistics
root=sys.argv[1]; G=2**30; PKG="net.wtpacs.viewershell"
agg=collections.defaultdict(list)
for d in sorted(x for x in os.listdir(root) if os.path.isdir(f"{root}/{x}")):
    v=json.load(open(f"{root}/{d}/visit.json")); p=v["result"]["page"]
    S=[json.loads(l) for l in open(f"{root}/{d}/samples.jsonl") if l.strip()]
    a=[s for s in S if s["device_ms"]<=p["startedAt"]][-1]
    b=[s for s in S if s["device_ms"]>=p["endedAt"]][0]
    def ui(s):
        apps=[q for q in s["procs"] if q["name"]==PKG]
        assert len(apps)<=1
        return apps[0]["threads"].get(str(apps[0]["pid"]),[None,0])[1] if apps else None, apps[0]["pid"] if apps else None, apps[0]["threads"].get(str(apps[0]["pid"]),["?"])[0] if apps else None
    def rm(s):
        return sum(t[1] for q in s["procs"] for t in q.get("threads",{}).values() if t[0]=="CrRendererMain")
    (u0,pid0,n0),(u1,pid1,n1)=ui(a),ui(b)
    gib=p["bytes"]/G
    r=dict(d=d,uis=round((u1-u0)/100/gib,2) if u0 is not None else None,rm=round((rm(b)-rm(a))/100/gib,2),pid=(pid0,pid1),name=n1,exact=p.get("exact"),failed=p.get("failed"),frames=p["frames"],fills=len(p["fills"]),bytes=p["bytes"])
    k="-".join(d.split("-")[1:]); agg[k].append(r)
for k in sorted(agg):
    rs=agg[k]; u=[r["uis"] for r in rs]; m=[r["rm"] for r in rs]
    print(f"{k:10} n={len(rs)} ui {min(u):.2f}-{max(u):.2f} med {statistics.median(u):.2f} | rm {min(m):.2f}-{max(m):.2f} | names {set(r['name'] for r in rs)} pidsame {all(r['pid'][0]==r['pid'][1] for r in rs)} frames {set(r['frames'] for r in rs)} fills {set(r['fills'] for r in rs)} failed {set(r['failed'] for r in rs)}")
    for r in rs:
        if r["exact"]: print("   ",r["d"],json.dumps(r["exact"])[:200])
print("-- within-round ratios: arm UI / same round wt renderer main, and arm UI / same round wt process ticks")
R={r["d"]:r for rs in agg.values() for r in rs}
for arm in ("port","shared"):
  for dec in ("d0","d1"):
    x=[];y=[]
    for d,r in R.items():
      rd,a,dd=d.split("-")
      if a==arm and dd==dec:
        w=R[f"{rd}-wt-{dec}"]; x.append(r["uis"]/w["rm"])
    print(arm,dec,"UI/wt-RM", f"{min(x):.2f}-{max(x):.2f} med {statistics.median(x):.2f}")
