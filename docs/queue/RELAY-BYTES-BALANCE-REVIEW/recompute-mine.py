import json,sys,statistics as st,collections as c
for f in sys.argv[1:]:
    g=c.defaultdict(list)
    for l in open(f):
        r=json.loads(l)
        if r.get('void') or not r.get('sentPerNeeded') or not r.get('s2c'): continue
        need=r['toClientBytes']/r['sentPerNeeded']
        g[(r.get('queuePkts'),r['cell'],r['arm'])].append(((r['toClientBytes']+1452*sum(r['s2c'][1:3]))/need, r['sentPerNeeded']))
    print('#',f)
    for k in sorted(g,key=str):
        v=g[k]; print(' ',k,len(v),'deliv %.2f sent %.2f'%(st.median(x[1] for x in v),st.median(x[0] for x in v)))
