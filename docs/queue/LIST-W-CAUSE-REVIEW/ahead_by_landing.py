"""Frames landed after each judged stop and before the wanted frame first landed, by link, cell, step and arm, with the
median time to the first landing (x) and to the wanted frame: the review's own count, defined by the wanted frame's landing
rather than by the step's wait. Usage: python3 -I ahead_by_landing.py ROWS"""
import json, sys, statistics as st
from collections import defaultdict, Counter
res = defaultdict(list)
for line in open(sys.argv[1]):
    r = json.loads(line)
    if r.get('void') or r['arm'] == 'T': continue
    steps = {'FLICK': [0], 'JUMPS': [1, 2]}.get(r['cell'])
    if not steps: continue
    for k in steps:
        if k >= len(r['stepAt']): continue
        t0 = r['stepAt'][k]; g = r['gestures'][k]; want = g[-1] if isinstance(g, list) else g
        w = [f['lastByte'] for f in r['landed'] if f['i'] == want and f['lastByte'] >= t0]
        if not w: continue
        tw = min(w)
        before = sorted(f['lastByte'] for f in r['landed'] if t0 <= f['lastByte'] < tw and f['i'] != want)
        res[(r['link'], r['cell'], k, r['arm'])].append((len(before), (before[0] - t0) if before else tw - t0, tw - t0))
for key in sorted(res):
    if key[0] not in ('c55', 'c725', 'f140'): continue
    v = res[key]
    print(key, len(v), dict(sorted(Counter(x[0] for x in v).items())), 'x med', round(st.median(x[1] for x in v)), 'wantAt med', round(st.median(x[2] for x in v)))
