"""path.cwnd and path.rtt_us at each counted visit's end, by link and arm, from the trial's rows (measured)."""
import json, sys, statistics as st
from collections import defaultdict
rows = sys.argv[1]
by = defaultdict(list)
for line in open(rows):
    r = json.loads(line)
    if r.get('void'):
        continue
    by[(r['link'], r['arm'])].append((r['path']['cwnd'], r['path']['rtt_us']))
print('link arm  n  cwnd MB min/median/max  rtt ms min/median/max')
for link in ['r40', 'r150', 'c725', 'c55', 'f230', 'f140']:
    for arm in ['T', 'L6', 'L2']:
        v = by[(link, arm)]
        c = sorted(x[0] / 1e6 for x in v); t = sorted(x[1] / 1e3 for x in v)
        print(f'{link:5}{arm:3}{len(v):4}  {c[0]:.2f} {st.median(c):.2f} {c[-1]:.2f}   {t[0]:.0f} {st.median(t):.0f} {t[-1]:.0f}')
