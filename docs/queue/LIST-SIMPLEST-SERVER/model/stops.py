import json,sys
rows=[json.loads(l) for l in open(sys.argv[1])]
by={(r['seen'],r['ackDelay'],r['lose'],r['link'],r['cell'],r['arm']):r for r in rows}
for a in sys.argv[2:]:
    worse=[];n=0
    for k,r in by.items():
        if k[5]!=a: continue
        b=by[k[:5]+('forget',)]
        n+=1
        d=(r.get('stop') or 0)-(b.get('stop') or 0)
        if abs(d)>1: worse.append((round(d),k[:5]))
    worse.sort()
    print(a,'vs forget: visits',n,'stop moved in',len(worse),'| most slower:',worse[-4:],'| most faster:',worse[:2])
