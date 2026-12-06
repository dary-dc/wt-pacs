import json,sys,random,statistics as st,collections
rows=[json.loads(l) for l in open(sys.argv[1])]
random.seed(7)
def med(v): return st.median(v)
def boot(a,p,n=4000):
    r=sorted(med(random.choices(a,k=len(a)))-med(random.choices(p,k=len(p))) for _ in range(n))
    return r[int(.025*n)],r[int(.975*n)-1]
def pk(r):
    for u in r.get('udp') or []:
        if u.startswith('udp :5433'):
            import re;m=re.search(r'server->client sent (\d+)',u); return int(m.group(1)) if m else None
M=[('firstPicture','t'),('rMs','t'),('rPassed','f'),('tMs','t'),('tPassed','f'),('bMs','t'),('bPassed','f'),('c1.onTime','m'),('c1.skipped','f'),('c2.onTime','m'),('c2.skipped','f'),('xMs','t')]
def get(r,k):
    if '.' in k: a,b=k.split('.'); return (r.get(a) or {}).get(b)
    return r.get(k)
cells=collections.OrderedDict()
for r in rows: cells.setdefault((r['id'],r['form'],r['cell']),[]).append(r)
for key,cs in cells.items():
    kept=[r for r in cs if not r.get('void') and not r.get('error')]
    arms={l for l in (r['label'] for r in kept)}
    base='P' if 'P' in arms else 'F'
    out=[]
    for k,kind in M:
        p=[get(r,k) for r in kept if r['label']==base]; p=[x for x in p if x is not None]
        if not p: continue
        aa=[get(r,k) for r in kept if r['label']=='AA']; aa=[x for x in aa if x is not None]
        for l in ['F','V','H']:
            if l==base: continue
            v=[get(r,k) for r in kept if r['label']==l]; v=[x for x in v if x is not None]
            if not v: continue
            d=med(v)-med(p); lo,hi=boot(v,p)
            if kind=='t':
                tol=max(30,.05*med(p),abs(med(aa)-med(p)) if aa else 0)
                c='tie' if abs(d)<=tol else ('unres' if lo<=0<=hi else ('BETTER' if d<0 else 'WORSE'))
            else:
                b= d>1 if kind=='m' else d<-1; w= d<-1 if kind=='m' else d>1
                c='BETTER' if b else 'WORSE' if w else 'tie'
            if c!='tie': out.append(f'{l}.{k}:{c}({d:+.0f} [{lo:.0f},{hi:.0f}])')
    print(' '.join(key),len(cs),len(kept),'|',' '.join(out))
