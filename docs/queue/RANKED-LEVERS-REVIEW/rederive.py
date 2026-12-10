import json,random,statistics as st,sys,collections
R=[json.loads(l) for l in open(sys.argv[1])]
med=st.median
def kept(a,f,c,m):
    m='refillMs' if (m=='fillMs' and c=='K') else m
    return [r[m] for r in R if r['label']==a and r['form']==f and r['cell']==c and not r['void'] and r.get(m) is not None]
def boot(x,y,n=4000,seed=1):
    rnd=random.Random(seed);v=[]
    for _ in range(n):
        v.append(med([rnd.choice(x) for _ in x])/med([rnd.choice(y) for _ in y]))
    v.sort();return v[int(.025*n)],v[int(.975*n)-1]
FORMS=['CLEAN','LTE','LOSS','DEEP103','DEEP18'];CELLS=['J1','J3','K']
def verdict(a,b,f,c,m):
    x,y=kept(a,f,c,m),kept(b,f,c,m);p,aa=kept('P',f,c,m),kept('AA',f,c,m)
    r=med(x)/med(y);lo,hi=boot(x,y)
    floor=max(0.05,30/med(p),abs(med(aa)/med(p)-1))
    v='help' if r<1-floor and hi<1 else 'COST' if r>1+floor and lo>1 else 'tie'
    prov=' prov' if min(len(x),len(y))<4 else ''
    return r,lo,hi,floor,v+prov,len(x),len(y)
pairs=[(a,'P') for a in ['AA','PB','A','AB','AW','AWB']]+[('AB','A'),('AW','A'),('AWB','AB'),('AB','PB')]
tally=collections.defaultdict(lambda: collections.Counter())
for a,b in pairs:
  print(f'== {a}/{b}')
  for f in FORMS:
    for c in CELLS:
      for m in ['fillMs','jumpMs']:
        r,lo,hi,fl,v,nx,ny=verdict(a,b,f,c,m)
        if b=='P': tally[a][v.split()[0]]+=1; tally[a]['prov']+= 'prov' in v
        print(f'{f:8}{c:3}{m:7} x{r:.3f} [{lo:.3f},{hi:.3f}] floor {fl:.3f} n{nx}/{ny} {v}')
for a,t in tally.items(): print(a,dict(t))
