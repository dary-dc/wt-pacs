"""Delivered and sent bytes per byte needed, from the rows on file; a dropped packet taken as 1 452 B."""
import json, glob, statistics, sys, collections
for f in sorted(glob.glob(sys.argv[1] + '/*.jsonl')):
    g = collections.defaultdict(list); lost = 0; noov = 0
    for l in open(f):
        r = json.loads(l)
        if not r.get('sentPerNeeded'): continue
        if not r.get('s2c'): noov += 1; continue
        need = r['toClientBytes'] / r['sentPerNeeded']
        s = r['s2c']; lost += s[1]
        g[(r.get('queuePkts', '-'), r.get('cell'), r['arm'])].append((r['sentPerNeeded'], (r['toClientBytes'] + 1452 * (s[1] + s[2])) / need, s[2]))
    print('##', f.split('/')[-1], 'rows without s2c:', noov, 'lost pkts total:', lost)
    for k in sorted(g, key=str):
        v = g[k]
        print('  q%s %-8s %-7s n%d delivered %.3f sent %.3f ovf %d' % (k[0], k[1], k[2], len(v), statistics.median(x[0] for x in v), statistics.median(x[1] for x in v), statistics.median(x[2] for x in v)))
