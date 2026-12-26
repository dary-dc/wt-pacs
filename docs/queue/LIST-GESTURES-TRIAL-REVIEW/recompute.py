import json, sys, statistics as st
from collections import defaultdict
rows=[]
for f in sys.argv[1:]:
    rows += [dict(json.loads(l), _f=f.split('/')[-1]) for l in open(f)]
g=defaultdict(list)
for r in rows: g[(r['_f'],r['link'],r['cell'],r['arm'])].append(r)
def flat(x):
    out=[]
    for e in x: out += e if isinstance(e,list) else [e]
    return out
for k in sorted(g):
    rs=g[k]
    steps=[r['steps'] for r in rs]
    cell=k[2]
    if cell=='JUMPS':
        w=[ [s[i] for s in steps] for i in range(len(steps[0]))]
        wait=' / '.join(f"{st.median(x):.0f}" for x in w)
    elif cell=='NORMAL':
        wait=f"{st.median([st.median(s) for s in steps]):.1f} (per-visit median step)"
    else:
        wait=f"{st.median([s[-1] for s in steps]):.0f} all={[round(s[-1]) for s in steps]}"
    nothing=[]; nbytes=[]
    for r in rs:
        pos=[0]+flat(r['gestures'])
        lo,hi=min(pos),max(pos)
        sh=set(r['shown'])
        n=[l for l in r['landed'] if (l['lastByte'] or 0)>r['gesturesAt'] and l['i'] not in sh and lo<=l['i']<=hi]
        nothing.append(len(n)); nbytes.append(sum(l['bytes'] for l in n))
    twice=[len(r['landed'])-len({l['i'] for l in r['landed']}) for r in rs]
    up=[r['telemetry']['sent']['bytes']-r['before']['sent']['bytes'] for r in rs]
    void=sum(1 for r in rs if r.get('void'))
    print(k[0][9:-6] or 'set1',k[1],cell,k[2+1],'n=',len(rs),'wait',wait,'| nothing med',st.median(nothing),nothing,'MB',round(max(nbytes)/1e6,1),'| twice',twice,'| up med',st.median(up),'void',void)
