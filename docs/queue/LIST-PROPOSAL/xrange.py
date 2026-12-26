"""Bytes landed after the gesture began, within its positions, for each byte of those shown: rows of the gestures' trial."""
import json,sys,statistics
from collections import defaultdict
d=defaultdict(list)
for fn in sys.argv[1:]:
    for l in open(fn):
        r=json.loads(l)
        if r.get('void'): continue
        stops=[0]+[i for s in r['gestures'] for i in (s if isinstance(s,list) else [s])]
        lo,hi=min(stops),max(stops)
        shown=set(r.get('shown') or [])
        late=[f for f in r.get('landed') or [] if f.get('lastByte') and f['lastByte']>=r['gesturesAt'] and lo<=f['i']<=hi]
        tot=sum(f['bytes'] or 0 for f in late); need=sum(f['bytes'] or 0 for f in late if f['i'] in shown)
        if need: d[(r['link'],r['cell'],r['arm'])].append(tot/need)
for k in sorted(d): print(*k, len(d[k]), '%.2f'%statistics.median(d[k]), '%.2f-%.2f'%(min(d[k]),max(d[k])))
