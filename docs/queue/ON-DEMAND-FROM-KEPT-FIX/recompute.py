import json,sys,statistics as st
from collections import defaultdict
M=2**32
def mul(seed):
    s=[seed & 0xffffffff]
    def imul(a,b): return ((a*b)&0xffffffff)
    def r():
        s[0]=(s[0]+0x6d2b79f5)&0xffffffff
        t=imul(s[0]^(s[0]>>15),1|s[0])
        t=((t+imul(t^(t>>7),61|t))&0xffffffff)^t
        return ((t^(t>>14))&0xffffffff)/M
    return r
def shuf(xs,r):
    a=list(xs)
    for k in range(len(a)-1,0,-1):
        j=int(r()*(k+1)); a[k],a[j]=a[j],a[k]
    return a
# §4's schedule: the review's recompute.py with §4's arms, speeds, rest arms and seed.
arms=['today','aa','nearby','c','c8']; sp=[20,30,40]
cells=[(a,s,0) for a in arms for s in sp]+[(a,s,1000) for a in ['today','nearby','c','c8'] for s in sp]
SEED=20261224
def lowmed(xs):
    s=sorted(xs); return s[min(len(s)-1,len(s)//2)] if s else None
def sweep(stepped,drawn,nxt):
    waits=[]
    for k,x in enumerate(stepped):
        until=(stepped[k+1]['at'] if k+1<len(stepped) else (nxt['at'] if nxt else float('inf')))
        w=[d[1]-x['at'] for d in drawn if d[0]==x['i'] and x['at']<=d[1]<until]
        waits.append(w[0] if w else None)
    shown=[w for w in waits if w is not None]
    return len(shown)/len(stepped), (st.median(shown) if shown else None), waits[-1]
rows=[json.loads(l) for l in open(sys.argv[1])]
byround=defaultdict(list)
for r in rows: byround[r['round']].append((r['arm'],r['speed'],r['restMs']))
for rd,got in sorted(byround.items()):
    exp=shuf(cells,mul(SEED+rd))
    print('round',rd,len(got),'order ok' if got==exp else 'ORDER DIFFERS')
agg=defaultdict(lambda: defaultdict(list))
for r in rows:
    n=r['n']; drawn=sorted([(e['i'],e['drawnMs']+r['issuedAt']) for e in r['events'] if e['type']=='shown'],key=lambda d:d[1])
    st_=r['stepped']; ds,dw,_=sweep(st_[:n-1],drawn,st_[n-1]); bs,bw,last=sweep(st_[n-1:],drawn,None)
    k=(r['restMs'],r['speed'],r['arm']); a=agg[k]
    a['downShown'].append(ds);a['downWait'].append(dw);a['backShown'].append(bs);a['settle'].append(last);a['held'].append(r['held']);a['kept'].append(r['kept']);a['err'].append(len(r['errors']));a['peak'].append(r['heldPeak']);a['first'].append(r['heldAtFirstStep']);a['t0'].append(r['toFrame0Ms'])
print('rest speed arm runs | downShown(true median) lowmed | downWait | backShown | settle | held | kept min | errs | heldPeak | heldAtFirstStep | toFrame0Ms')
for k in sorted(agg):
    a=agg[k]; f=lambda xs:[x for x in xs if x is not None]
    print(k,len(a['downShown']),'| %.3f %.3f'%(st.median(a['downShown']),lowmed(a['downShown'])),'|',round(st.median(f(a['downWait'])) if f(a['downWait']) else -1),'| %.3f'%st.median(a['backShown']),'|',(round(st.median(f(a['settle']))) if f(a['settle']) else None),'none:',a['settle'].count(None),'|',st.median(a['held']),'|',min(a['kept']),'|',sum(a['err']),'|',st.median(a['peak']),'|',st.median(a['first']),'|',round(st.median(a['t0'])))
