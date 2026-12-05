import json,sys,statistics as st
from collections import defaultdict
for f in sys.argv[1:]:
    allr=[json.loads(l) for l in open(f)]; r=[x for x in allr if "round" in x]; dg=[x for x in allr if x.get("kind")=="digests"]
    for s in sorted(set(x["series"] for x in dg)):
        d=[x for x in dg if x["series"]==s]; print("  digests",s,[ (x["arm"],len(x["sha"]),len(x["failures"])) for x in d], "same:", all(x["sha"]==d[0]["sha"] for x in d))
    print("==",f,len(r),"rows; errors",sum(1 for x in r if x.get('error')))
    order=defaultdict(list)
    by=defaultdict(dict)
    for x in r:
        order[(x['series'],x['round'])].append(x['arm'])
        by[(x['series'],x['round'])][x['arm']]=x
    print(" orders:",sorted(set(tuple(v) for v in order.values())))
    print(" routes:",sorted(set(tuple(x['routes']) for x in r)),"trees",sorted(set(x['tree'] for x in r)))
    for s in sorted(set(k[0] for k in by)):
        rounds=[by[k] for k in by if k[0]==s]
        for m in ['decodeMs','fillMs']:
            if rounds[0]['A'].get(m) is None: continue
            A=st.median(x['A'][m] for x in rounds)
            aa=[x['A2'][m]/x['A'][m] for x in rounds]; da=[x['D'][m]/x['A'][m] for x in rounds]
            print(f"  {s} {m}: A {A} A2/A {st.median(aa):.3f} [{min(aa):.3f}-{max(aa):.3f}] D/A {st.median(da):.3f} [{min(da):.3f}-{max(da):.3f}] D<A all rounds: {all(v<1 for v in da)}")
