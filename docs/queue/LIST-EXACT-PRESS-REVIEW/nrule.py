import json,sys,statistics as st,math
from collections import defaultdict
r=[json.loads(l) for l in open(sys.argv[1])]
print(len(r),'rounds',sorted({x['round'] for x in r}),'void',[(x['link'],x['arm'],x['cell']) for x in r if x['void']])
d=defaultdict(dict)
for x in r:
  if not x['void']: d[(x['link'],x['cell'])].setdefault(x['arm'],{})[x['round']]=x['pressMs']
mx=0
for k,a in sorted(d.items()):
  for p,q in (('L6','T'),('L2','T'),('L6','L2')):
    rs=sorted(set(a.get(p,{}))&set(a.get(q,{})))
    if len(rs)<2: print(k,p,q,'n<2',rs); continue
    df=[a[p][i]-a[q][i] for i in rs]; s=st.stdev(df); dl=max(100,0.1*st.median(a[q].values()))
    n=max(6,math.ceil((2.1*s/dl)**2)); mx=max(mx,n)
    if n>6: print(k,p,q,'s',round(s),'delta',dl,'n',n)
print('max n',mx)
