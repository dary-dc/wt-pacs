import json,sys,statistics as st,collections
rows=[json.loads(l) for f in sys.argv[1:] for l in open(f)]
g=collections.defaultdict(list)
for x in rows:
    if x.get('void') : continue
    ups=[u for u in x['up'] if u[0]>=x['gesturesAt']-1] if x.get('gesturesAt') else x['up']
    ops=collections.Counter(u[2] for u in ups)
    gaps=[b[0]-a[0] for a,b in zip(ups,ups[1:])]
    nsteps=len(x.get('steps') or [])
    span=(x['stepAt'][-1]-x['stepAt'][0]) if x.get('stepAt') else 0
    g[(x['cell'],x['link'],x['arm'])].append((len(ups),sum(u[1] for u in ups),min(gaps) if gaps else None,nsteps,span,dict(ops),max(u[1] for u in ups) if ups else 0))
print("cell link arm | visits | msgs med (min-max) | bytes med | max msg B | min gap ms | steps | span ms | ops(first)")
for k in sorted(g):
    v=g[k]; m=[a[0] for a in v]; b=[a[1] for a in v]; gp=[a[2] for a in v if a[2] is not None]
    print(*k,"|",len(v),"|",st.median(m),f"({min(m)}-{max(m)})","|",st.median(b),"|",max(a[6] for a in v),"|",min(gp) if gp else '-',"|",v[0][3],"|",v[0][4],"|",v[0][5])
