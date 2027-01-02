import json,statistics as st,sys,math
from collections import defaultdict
r=[json.loads(l) for l in open(sys.argv[1])]
T975={1:12.706,2:4.303,3:3.182,4:2.776,5:2.571,6:2.447,7:2.365,8:2.306}
print('n',len(r),'void',sum(1 for x in r if x['void']), 'voidtype',{type(x['void']).__name__ for x in r})
vc=defaultdict(int)
for x in r:
  if x['void']: vc[(x['link'],x['arm'],x['cell'])]+=1
print(dict(vc))
print('labels', defaultdict(int,{}), set(tuple(x['labels'][-1:]) for x in r))
d=defaultdict(dict); ahead=defaultdict(list); last=defaultdict(list)
for x in r:
  if x['void']: continue
  w=x['pressMs']; lab=x['labels'][-1] if x['labels'] else None
  if lab!='✓ Lossless': w=15000
  d[(x['link'],x['cell'])].setdefault(x['arm'],{})[x['round']]=w
  pa=x['pressAt']; ex=[l for l in x['landed'] if l['i']==50]
  if ex:
    lb=ex[0]['lastByte']; last[(x['link'],x['cell'],x['arm'])].append(lb-pa)
    ahead[(x['link'],x['cell'],x['arm'])].append(sum(1 for l in x['landed'] if l['i']<50 and pa<l['lastByte']<=lb))
for k in sorted(d):
  a=d[k]; out=[k[0],k[1]]+[ '%s=%d(n%d)'%(arm,st.median(a[arm].values()),len(a[arm])) for arm in ('T','L6','L2')]
  for p,q in (('L6','T'),('L2','T'),('L6','L2')):
    rs=sorted(set(a[p])&set(a[q])); df=[a[p][i]-a[q][i] for i in rs]
    m=st.mean(df); s=st.stdev(df); h=T975[len(df)-1]*s/math.sqrt(len(df))
    out.append('%s-%s med%+d mean%+.0f [%+.0f,%+.0f] n%d'%(p,q,st.median(df),m,m-h,m+h,len(df)))
  print(' | '.join(out))
for k in sorted(ahead): print(k,'ahead med',st.median(ahead[k]),ahead[k],'lastbyte med',st.median(last[k]))
