import json, sys, statistics as st, random
import numpy as np
rows=[json.loads(l) for l in open(sys.argv[1])]
print(len(rows),'rows', sum(r['void'] for r in rows),'void')
P=140000
per=None
for kb in (250,50):
  rs=[r for r in rows if r['kb']==kb]
  # protocol checks
  for r in rs:
    i=r['round']; exp=(2*i+1)*P//48
    if r['seed']!=2000+i: print('seed mismatch',r)
    if abs(r['trace_offset_ms']-exp)>3: print('offset',r['trace_offset_ms'],exp)
  order=[(r['round'],r['arm']) for r in rs]
  bad=[i for i in range(24) if [a for (j,a) in order if j==i]!=(['push iw 12000','push iw 38400'] if i%2==0 else ['push iw 38400','push iw 12000'])]
  print(kb,'order bad rounds',bad, 'n', len(rs))
  by={a:{r['round']:r for r in rs if r['arm']==a and not r['void'] and r['ms'] is not None} for a in ('push iw 12000','push iw 38400')}
  b,t=by['push iw 12000'],by['push iw 38400']
  ks=sorted(set(b)&set(t))
  for f in ('ms','session_ms'):
    d=np.array([t[k][f]-b[k][f] for k in ks])
    rng=np.random.default_rng(0)
    bs=np.median(rng.choice(d,(20000,len(d))),axis=1)
    print(kb,f,'base med %.1f'%st.median(b[k][f] for k in b),'diff %.1f [%.1f, %.1f]'%(np.median(d),*np.percentile(bs,[2.5,97.5])),'wins %d/%d'%((d<0).sum(),len(d)), '%% %.1f'%(100*np.median(d)/st.median(b[k][f] for k in b)))
  print(kb,'lost mean 12000 %.2f 38400 %.2f'%(st.mean(b[k]['lost'] for k in b),st.mean(t[k]['lost'] for k in t)))
  print(kb,'cong mean 12000 %.2f 38400 %.2f'%(st.mean(b[k]['cong'] for k in b),st.mean(t[k]['cong'] for k in t)), 'cong>0 frac 38400 %.2f'%np.mean([t[k]['cong']>0 for k in t]))
  morel=sum(t[k]['lost']>b[k]['lost'] for k in ks); print(kb,'38400 lost more in',morel,'of',len(ks))
  lf=[k for k in ks if b[k]['lost']==0 and t[k]['lost']==0]
  for f in ('ms','session_ms'):
    d=[t[k][f]-b[k][f] for k in lf]
    print(kb,'lossfree pairs',len(lf),f,'median %.1f'%st.median(d) if d else '-', 'wins %d'%sum(x<0 for x in d))
  print(kb,'ask range', min(r['ms'] for r in rs if r['ms']), max(r['ms'] for r in rs if r['ms']))
  print(kb,'transport sample', rs[0]['transport'][:200])
