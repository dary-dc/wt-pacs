"""BBR-COST-FIX-REVIEW: the fix's new per-visit numbers, from the raw rows (argv: RANKED-LEVERS' rows-levers-1210.jsonl, RANKED-ADOPT's rows.jsonl)."""
import json, re, sys
UDP = re.compile(r'udp :5433 client->server .*\| server->client sent (\d+) lost (\d+) overflowed (\d+)')
def over(r):
    for u in r.get('udp', []):
        m = UDP.search(u)
        if m: return int(m.group(3))
for path, labels in ((sys.argv[1], ('AB', 'PB', 'AWB')), (sys.argv[2], ('A',))):
    for r in (json.loads(l) for l in open(path)):
        if r['form'] != 'LOSS' or r['label'] not in labels or 'lost_bytes' not in r.get('server', {}): continue
        s = r['server']
        print(f"{path.split('/')[-1][:3]} {r['label']:3} round {r['round']} {r['cell']:2} lost {s['lost_bytes']/1e6:6.2f} MB"
              f" over {over(r)!s:>6} cwnd {s['cwnd']/1e3:7.1f} kB rtt {s.get('rtt_us', 0)/1e3:6.1f} ms"
              f" fill {r.get('fillMs') or 0:7.0f} void {r.get('void')} err {bool(r.get('error'))}")
