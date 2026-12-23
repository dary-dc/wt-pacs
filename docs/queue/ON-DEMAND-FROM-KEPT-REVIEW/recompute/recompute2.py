import json,sys,statistics as st
from collections import defaultdict
rows=[json.loads(l) for l in open(sys.argv[1])]
per=defaultdict(dict); paints=defaultdict(list); dps=defaultdict(list); dec=defaultdict(list); cpu=[]
for r in rows:
    n=r['n']; s=r['stepped']
    drawn=sorted([(e['i'],e['drawnMs']+r['issuedAt']) for e in r['events'] if e['type']=='shown'],key=lambda d:d[1])
    down=s[:n-1]; end=s[n-1]['at']
    ok=0
    for k,x in enumerate(down):
        until=down[k+1]['at'] if k+1<len(down) else end
        ok+=any(d[0]==x['i'] and x['at']<=d[1]<until for d in drawn)
    during=[d for d in drawn if down[0]['at']<=d[1]<end]
    p=sum(1 for k,d in enumerate(during) if k==0 or d[0]!=during[k-1][0])
    key=(r['restMs'],r['speed'],r['arm'])
    per[key][r['round']]=round(ok/len(down),2); paints[key].append(p/len(down))
    d=[e['decoded'] for e in r['events'] if e['type']=='progress']
    dps[key].append((max(d)-min(d)+1)/len(s) if d else 0)
    dec[key].append(r.get('decodeMs')); cpu.append(r.get('cpuBusy') or 0)
for k in sorted(per):
    if k[0]==0 and k[1] in (20,30) or k[1]==30:
        print(k,[per[k][i] for i in sorted(per[k])],'paints %.2f dps %.2f'%(st.median(paints[k]),st.median(dps[k])),'decodeMs',dec[k][0] if not isinstance(dec[k][0],dict) else list(dec[k][0].items())[:3])
print('cpu max %.2f'%max(cpu))
