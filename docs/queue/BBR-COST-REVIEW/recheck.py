"""BBR-COST-REVIEW: re-derive bbr-cost.md §1 from the raw rows, written blind of BBR-COST's scripts."""
import json, re, sys
from collections import defaultdict

def load(path):
    return [json.loads(l) for l in open(path)]

UDP = re.compile(r'udp :5433 client->server .*\| server->client sent (\d+) lost (\d+) overflowed (\d+)')

def relay(r):
    for u in r.get('udp', []):
        m = UDP.search(u)
        if m:
            return tuple(map(int, m.groups()))
    return (None, None, None)

def table(rows, form, labels, title):
    print(f"== {title}: form {form}")
    for lab in labels:
        vs = [r for r in rows if r['form'] == form and r['label'] == lab]
        withsrv = [r for r in vs if r.get('server') and 'lost_bytes' in r['server']]
        blown = [r for r in withsrv if r['server']['lost_bytes'] > 1e6]
        calm = [r for r in withsrv if r['server']['lost_bytes'] <= 1e6]
        rng = lambda xs: f"{min(xs):.2f}-{max(xs):.2f}" if xs else "-"
        print(f" {lab}: visits {len(vs)} with server counters {len(withsrv)} void {sum(1 for r in vs if r.get('void'))}"
              f" error {sum(1 for r in vs if r.get('error'))} | blown(>1MB lost) {len(blown)}")
        if blown:
            print(f"   blown lost MB {rng([r['server']['lost_bytes']/1e6 for r in blown])}"
                  f" over {rng([relay(r)[2] for r in blown if relay(r)[2] is not None])}"
                  f" rand {rng([relay(r)[1] for r in blown if relay(r)[1] is not None])}"
                  f" cwnd kB {rng([r['server']['cwnd']/1e3 for r in blown])}")
        if calm:
            print(f"   calm lost MB {rng([r['server']['lost_bytes']/1e6 for r in calm])}"
                  f" over {rng([relay(r)[2] for r in calm if relay(r)[2] is not None])}"
                  f" rand {rng([relay(r)[1] for r in calm if relay(r)[1] is not None])}"
                  f" cwnd kB {rng([r['server']['cwnd']/1e3 for r in calm])}")
        for cell in ('J1', 'J3', 'K'):
            for name, grp in (('calm', calm), ('blown', blown)):
                g = [r for r in grp if r['cell'] == cell and r.get('fillMs')]
                if g:
                    print(f"   {cell} {name} n {len(g)} fill s {rng([r['fillMs']/1e3 for r in g])}"
                          f" sent/written x {rng([r['server']['udp_tx_bytes']/r['server']['bytes'] for r in g])}")
        mx = max((r['server']['lost_bytes'] for r in withsrv), default=0) / 1e6
        print(f"   max lost in any visit {mx:.2f} MB")

lev = load(sys.argv[1]); ad = load(sys.argv[2])
table(lev, 'LOSS', ['AB', 'PB', 'A', 'P', 'AW', 'AWB', 'AA'], 'RANKED-LEVERS rows-levers-1210.jsonl')
print('labels in adopt', sorted(set(r['label'] for r in ad)), sorted(set(r['form'] for r in ad)))
table(ad, 'LOSS', sorted(set(r['label'] for r in ad)), 'RANKED-ADOPT rows.jsonl')
for form in ('DEEP18',):
    table(lev, form, ['A', 'P', 'AB', 'PB'], 'RANKED-LEVERS')
