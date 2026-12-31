import json,sys,ast
def V(v): return ast.literal_eval(v) if isinstance(v,str) else v
out=[]
for src in sys.argv[1:]:
  for l in open(src):
    r=json.loads(l)
    if r['cell']!='FLICK' or r['link']!='r40' or r['arm'] not in('D','DS') or '--loss 3 ' not in (r.get('loss') or ''): continue
    t0=r['gesturesAt']; land={d['i']:d['lastByte'] for d in V(r['landed'])}
    e15,e24=land.get(15),land.get(24)
    dr=V(r.get('drops') or [])
    n=lambda lo,hi: sum(x[2] for x in dr if lo<=x[0]<hi)
    ov=n(t0,e24+1); tail=n(e24-300,e24+1)
    out.append((src[-12:],r['arm'],r['round'],r['steps'][0],e24-e15,ov,tail))
for o in out: print(*o)
import collections
for a in('D','DS'):
  s=[o for o in out if o[1]==a]
  print(a,len(s),'ov',sum(o[5]>0 for o in s),'tail',sum(o[6]>0 for o in s),'>1590',sum(o[3]>1590 for o in s))
t=[o for o in out if o[6]>0]; nt=[o for o in out if o[6]==0]
print('tail: late',sum(o[3]>1590 for o in t),'/',len(t),' no tail: late',sum(o[3]>1590 for o in nt),'/',len(nt))
