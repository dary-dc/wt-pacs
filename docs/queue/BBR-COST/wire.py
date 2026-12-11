import json,re,sys,statistics as st
from collections import defaultdict
rows=[json.loads(l) for l in open(sys.argv[1])]
agg=defaultdict(lambda: defaultdict(list))
for r in rows:
    if r.get('void') or r.get('error'): continue
    s=r.get('server') or {}
    k=(r['form'],r['cell'],r['label'])
    a=agg[k]
    for f in ('fillMs','jumpMs'):
        if r.get(f) is not None: a[f].append(r[f])
    if 'udp_tx_bytes' in s:
        a['tx'].append(s['udp_tx_bytes']/1e6); a['lostB'].append(s['lost_bytes']/1e6); a['need'].append(s['bytes']/1e6)
        a['cwnd'].append(s['cwnd']/1e3)
    for u in r.get('udp',[]):
        m=re.search(r'udp :5433 client->server.*server->client sent (\d+) lost (\d+) overflowed (\d+) codel (\d+)',u)
        if m: a['rsent'].append(int(m[1])); a['rlost'].append(int(m[2])); a['rover'].append(int(m[3]))
md=lambda v: f"{st.median(v):.2f}" if v else "-"
print("form cell arm n fill_ms jump_ms need_MB tx_MB lost_MB relay_sent relay_randomloss relay_overflow cwnd_kB")
for k in sorted(agg):
    if k[2] not in ('P','PB','A','AB'): continue
    a=agg[k]
    print(*k,len(a['tx']),md(a['fillMs']),md(a['jumpMs']),md(a['need']),md(a['tx']),md(a['lostB']),md(a['rsent']),md(a['rlost']),md(a['rover']),md(a['cwnd']))
