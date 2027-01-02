"""What was ahead of the wanted frame at each stop, by arm (measured, then derived). docs/transport/evidence/w-arms.md §1

Per visit and judged step: the frames landed between the input and the wanted frame (`landed`), their bytes, the
interval between landings (the rate the link or W gave), and the visit's end `path.cwnd` and `path.rtt_us`.
"""
import json, sys, statistics as st
from collections import defaultdict

LINKS = {'c725': (103e6 / 8, 0.026), 'c55': (103e6 / 8, 0.055), 'f140': (230e6 / 8, 0.140), 'f230': (230e6 / 8, 0.010),
         'r40': (20e6 / 8, 0.040), 'r150': (20e6 / 8, 0.150)}
STEPS = {'FLICK': [0], 'JUMPS': [0, 1, 2], 'BURST': [3, 4, 5], 'RETURN': [1]}
cells = defaultdict(list)
for line in open(sys.argv[1]):
    r = json.loads(line)
    if r.get('void') or r.get('error') or r['cell'] not in STEPS:
        continue
    for k in STEPS[r['cell']]:
        if k >= len(r['steps']):
            continue
        t0, wait = r['stepAt'][k], r['steps'][k]
        want = r['gestures'][k][-1] if isinstance(r['gestures'][k], list) else r['gestures'][k]
        got = sorted((f['lastByte'], f['i'], f['bytes']) for f in r['landed'] if t0 <= f['lastByte'] <= t0 + wait + 2)
        ahead = [g for g in got if g[1] != want]
        gaps = [b[0] - a[0] for a, b in zip(got, got[1:])]
        cells[(r['link'], r['cell'], k, r['arm'])].append(dict(
            wait=wait, n=len(ahead), bytes=sum(g[2] for g in ahead), first=got[0][0] - t0 if got else None,
            gap=st.median(gaps) if gaps else None, cwnd=r['path']['cwnd'], rtt=r['path']['rtt_us'] / 1e3))
print('link cell step arm visits | frames ahead: count by n | bytes ahead MB median max | landing interval ms median | wait ms median | end cwnd MB median | end rtt ms median max')
for (link, cell, k, arm), v in sorted(cells.items(), key=lambda x: (list(LINKS).index(x[0][0]), x[0][1], x[0][2], x[0][3])):
    count = defaultdict(int)
    for x in v:
        count[x['n']] += 1
    b = [x['bytes'] / 1e6 for x in v]
    g = [x['gap'] for x in v if x['gap'] is not None]
    print(f"{link:5}{cell:6}{k} {arm} {len(v):3} | {dict(sorted(count.items()))} | {st.median(b):.2f} {max(b):.2f} | "
          f"{st.median(g) if g else float('nan'):.0f} | {st.median(x['wait'] for x in v):.0f} | "
          f"{st.median(x['cwnd'] for x in v) / 1e6:.2f} | {st.median(x['rtt'] for x in v):.0f} {max(x['rtt'] for x in v):.0f}")

print('\nc55 and c725, each arm, FLICK and JUMPS\'s second step: end rtt ms (in flight ≈ rtt × R when the link is full), by frames ahead')
for link in ['c725', 'c55']:
    for arm in sorted({a for (l, _, _, a) in cells if l == link}):
        byn = defaultdict(list)
        for cell, k in [('FLICK', 0), ('JUMPS', 1)]:
            for x in cells[(link, cell, k, arm)]:
                byn[x['n']].append(x['rtt'])
        R = LINKS[link][0]
        if byn:
            print(link, arm, '  '.join(f"{n} ahead: {len(v)} visits, rtt median {st.median(v):.0f} ({min(v):.0f}-{max(v):.0f}), in flight {st.median(v) / 1e3 * R / 1e6:.2f} MB"
                                       for n, v in sorted(byn.items())))
