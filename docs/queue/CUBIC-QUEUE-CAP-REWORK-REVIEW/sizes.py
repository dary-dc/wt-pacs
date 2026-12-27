#!/usr/bin/env python3
"""Each drain read by its size in packets, split at the receiver's 10: reads, misses over 1.25 x the least, the misses' excess (ms)."""
import json,re,sys,collections
P=re.compile(r'(\w+)=("[^"]*"|[^ ]+)')
out=collections.defaultdict(list)
for f in sys.argv[1:]:
  for l in open(f):
    r=json.loads(l)
    link=r.get('link') or r['cell']
    for d in r['drain']:
      kv={k:v.strip('"') for k,v in P.findall(d)}
      if 'read_least_ms' not in kv: continue
      L=float(kv['least_ms']); rd=float(kv['read_least_ms']); rate=float(kv['rate_mbit_s'])
      pk=rate*1e6/8*L/1e3/1452
      out[link].append((pk,rd/L,rd-L,kv['verdict'],r['arm']))
for link in ['K1','R1D','R2I','WIFI-HELD','NB500','CELL-LONG','WIFI-LONG']:
  xs=out[link]
  for lo,hi in [(0,10),(10,16),(16,32),(32,1e9)]:
    s=[x for x in xs if lo<=x[0]<hi]
    m=[x for x in s if x[1]>1.25]
    print(link,f"[{lo},{hi})",len(s),len(m), (round(min(x[2] for x in m),1),round(max(x[2] for x in m),1)) if m else '')
  print(link,'verdicts',collections.Counter(x[3] for x in xs))
