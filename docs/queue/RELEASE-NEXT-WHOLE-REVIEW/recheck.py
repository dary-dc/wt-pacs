# The review's own recomputation, four scripts in one file, each run by itself (python3 -I) with the rows of claude/release-next-whole e64156c69 copied to /tmp/rv/{cellular,wifi,edge}.jsonl.
import json,sys,statistics as st,hashlib
link=sys.argv[1]
rows=[json.loads(l) for l in open(f'/tmp/rv/{link}.jsonl')]
from collections import Counter
print('dups',[k for k,v in Counter((r['round'],r['arm'],r['cell']) for r in rows).items() if v>1])
print('void',sum(bool(r.get('void')) for r in rows), Counter((r['arm'],r['cell']) for r in rows if r.get('void')))
print('banners',Counter((r['arm'],r['banner']) for r in rows))
c=[r for r in rows if not r.get('void')]
def val(r,k):
    return r.get(k)
reads={'open':['firstMs'],'jump':['jumpMs'],'scroll':['onTime','stopMs'],'pause':['askMs'],'restart':['afterRestartMs'],'refused':['afterCloseMs']}
for cell,ks in reads.items():
  for k in ks:
    m={};by={}
    for a in ['v0','g13','next']:
      xs={r['round']:r[k] for r in c if r['arm']==a and r['cell']==cell and r.get(k) is not None}
      by[a]=xs; m[a]=st.median(xs.values()) if xs else None
    def pair(a,b,higher_worse=True):
      rs=sorted(set(by[a])&set(by[b])); d=[by[b][x]-by[a][x] for x in rs]
      w=sum((x>0) if higher_worse else (x<0) for x in d)
      return (st.median(d) if d else None, f'{w}/{len(d)}')
    hw = k!='onTime'
    print(cell,k,m,'g13-v0',pair('v0','g13',hw),'next-v0',pair('v0','next',hw),'next-g13',pair('g13','next',hw))
# firstMs pooled across all cells but refused
for a in ['v0','g13','next']:
  xs=[r['firstMs'] for r in c if r['arm']==a and r['cell']!='refused' and r.get('firstMs') is not None]
  print('firstMs pooled',a,len(xs),st.median(xs))
# exactness
bad=[(r['arm'],r['cell'],r['round']) for r in c for e in [r.get('end') or {}] if e.get('inexact')]
print('inexact',bad)
print('received<64 non-refused',[(r['arm'],r['cell'],r['round'],(r.get('end')or{}).get('received')) for r in c if r['cell'] not in('refused','pause') and (r.get('end')or{}).get('received')!=64])
spn=[(r['arm'],r['cell'],r.get('sentPerNeeded')) for r in c if r.get('sentPerNeeded') is not None]
for a in ['v0','g13','next']:
  per={}
  for ar,ce,v in spn:
    if ar==a: per.setdefault(ce,[]).append(v)
  print('spn',a,{k:round(st.median(v),2) for k,v in per.items()}, 'max', round(max(v for ar,ce,v in spn if ar==a),2))
print('dials restart',Counter((r['arm'],r.get('dials')) for r in c if r['cell']=='restart'))
print('dials refused',Counter((r['arm'],r.get('dials')) for r in c if r['cell']=='refused'))
print('filledBeforeRestart',[(r['arm'],r['round']) for r in c if r.get('filledBeforeRestart')])
print('pageErrors non-refused',[(r['arm'],r['cell'],r['round'],r['pageErrors']) for r in c if r.get('pageErrors') and r['cell']!='refused'])
# order check
for rd in sorted(set(r['round'] for r in rows)):
  got=[(r['arm'],r['cell']) for r in sorted([r for r in rows if r['round']==rd],key=lambda r:r['at'])]
  print('round',rd,'first3',got[:3])
import json,sys,statistics as st
for link in ['cellular','wifi']:
  c=[json.loads(l) for l in open(f'/tmp/rv/{link}.jsonl')]; c=[r for r in c if not r.get('void')]
  for a in ['v0','g13','next']:
    xs=[(r.get('end') or {}).get('firstPicture') for r in c if r['arm']==a and r['cell']!='refused']
    xs=[x for x in xs if x is not None]
    op=[(r.get('end') or {}).get('firstPicture') for r in c if r['arm']==a and r['cell']=='open']
    print(link,a,len(xs),st.median(xs),'open-only',st.median([x for x in op if x is not None]))
import json,statistics as st
for link in ['cellular','wifi']:
  c=[json.loads(l) for l in open(f'/tmp/rv/{link}.jsonl')]; c=[r for r in c if not r.get('void')]
  for cell in ['open','jump','scroll','pause','restart']:
    g={r['round']:(r.get('end') or {}).get('firstPicture') for r in c if r['arm']=='g13' and r['cell']==cell}
    n={r['round']:(r.get('end') or {}).get('firstPicture') for r in c if r['arm']=='next' and r['cell']==cell}
    d=[n[k]-g[k] for k in g if k in n and g[k] is not None and n[k] is not None]
    print(link,cell,'next-g13 page firstPicture',[round(x) for x in d], 'worse',sum(x>0 for x in d))
import json,hashlib,struct
arms=['v0','g13','next'];cells="open,jump,scroll,pause,restart,refused".split(',')
for link in ['cellular','wifi']:
  rows=[json.loads(l) for l in open(f'/tmp/rv/{link}.jsonl')]
  ok=0
  for rd in range(5):
    v=[(a,c) for a in arms for c in cells]
    h=hashlib.sha256(f"release-next-whole-2026-12-27/{link}/{rd}".encode()).digest();k=0
    for i in range(len(v)-1,0,-1):
      if k+4>len(h): h=hashlib.sha256(h).digest();k=0
      x=struct.unpack('<I',h[k:k+4])[0];k+=4;j=x%(i+1);v[i],v[j]=v[j],v[i]
    got=[(r['arm'],r['cell']) for r in sorted([r for r in rows if r['round']==rd],key=lambda r:r['at'])]
    print(link,rd,got==v)
