import json, collections, statistics as st, math, sys
T={1:12.706,2:4.303,3:3.182,4:2.776,5:2.571,6:2.447,7:2.365,8:2.306,9:2.262,10:2.228}
r=[json.loads(l) for l in open(sys.argv[1])]
W=collections.defaultdict(dict)
for x in r:
  if x['void']: continue
  st_=x['steps']
  names=['stop'] if len(st_)==1 else [f's{i+1}' for i in range(len(st_))]
  if x['cell']=='SMALL': names=['jump']; st_=st_[:1]+[x['allViewableMs']]; names=['jump','whole']
  for n,w in zip(names,st_): W[(x['link'],x['cell'],n)].setdefault(x['arm'],{})[x['round']]=w
def pair(a,b):
  d=[a[k]-b[k] for k in a if k in b]
  if len(d)<2: return None
  m=st.mean(d); h=T[len(d)-1]*st.stdev(d)/math.sqrt(len(d))
  return len(d),st.median(d),m-h,m+h
for k,arms in sorted(W.items()):
  t=arms.get('T',{})
  out=[f"{k[0]:5}{k[1]:12}{k[2]:6}"]+[f"{a}{st.median(arms[a].values()):7.0f}" for a in ('T','TS','D','T-cubic','D-cubic') if a in arms]
  for a,b in (('TS','T'),('D','T'),('D-cubic','T-cubic')):
    if a in arms and b in arms:
      p=pair(arms[a],arms[b])
      if p: out.append(f"|{a}-{b} n{p[0]} {p[1]:+.0f} [{p[2]:+.0f},{p[3]:+.0f}] {'GAIN' if p[3]<0 else 'LOSS' if p[2]>0 else 'same'}")
  print(' '.join(out))
