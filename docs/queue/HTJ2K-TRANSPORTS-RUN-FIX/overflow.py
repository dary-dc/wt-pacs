"""Server->client queue overflow per form and arm, from the counted rows (fixer's own code)."""
import json, statistics, sys
from pathlib import Path
rows = [json.loads(l) for f in sorted(Path(sys.argv[1]).glob('*-run-*.jsonl')) for l in f.read_text().splitlines() if l.strip()]
forms = ['b3-150','r3-150','b1-150','r1-150','c150','b3-40','r3-40','b1-40','r1-40','c40']
arms = ['WT',"WT'",'H3','H2','WS']
def frac(d): return d['overflowed'] / (d['sent'] + d['lost'] + d['overflowed'] + d['codel'])
print('c->s overflow total', sum(r['relay']['client->server']['overflowed'] for r in rows))
print('form arm | visits>5000 % | median frac | median overflowed (plain) | median sent (plain)')
for f in forms:
    for a in arms:
        v = [r for r in rows if r['form']==f and r['arm']==a]
        s = [r['relay']['server->client'] for r in v if r['relay']['server->client']['sent']]
        p = [r['relay']['server->client'] for r in v if r['kind']=='plain']
        print(f, a, '|', round(100*sum(d['overflowed']>5000 for d in s)/len(s)), '|', f"{statistics.median(map(frac,s)):.3f}", '|',
              statistics.median(d['overflowed'] for d in p), '|', statistics.median(d['sent'] for d in p))
for f in ['c40','b1-40','r1-40','b3-40','r3-40']:
    j = [r for r in rows if r['form']==f and r['arm']=='WT' and r['kind']=='jump' and r.get('J') is not None]
    hi = [r['J'] for r in j if r['relay']['server->client']['overflowed']>5000]; lo = [r['J'] for r in j if r['relay']['server->client']['overflowed']<=5000]
    print('WT J', f, 'overflow', len(hi), hi and round(statistics.median(hi)/1000,2), 'none', len(lo), lo and round(statistics.median(lo)/1000,2))
