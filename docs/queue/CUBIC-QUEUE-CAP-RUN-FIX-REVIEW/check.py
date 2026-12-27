"""Recompute the numbers 639deb690 adds to §The run, from the viewer rows only.
Usage: python3 -I check.py rows-viewer-2026-12-27.jsonl
A miss is a drain line whose read_least_ms exceeds 1.25 x its least_ms."""
import json, re, statistics as st, sys
from collections import defaultdict

FIELD = re.compile(r'(\w+)=("[^"]*"|\S+)')
rows = [json.loads(line) for line in open(sys.argv[1])]
cells = defaultdict(list)
for r in rows:
    if not r['void']:
        cells[(r['link'], r['arm'])].append(r)

def drain_lines(r):
    for line in r['drain']:
        d = {k: v.strip('"') for k, v in FIELD.findall(line)}
        yield float(d['at_ms']), float(d['least_ms']), float(d['read_least_ms']), d['verdict']

for link in sorted({k[0] for k in cells}):
    for arm in ('Q2', 'Q3'):
        visits = cells[(link, arm)]
        lets, reads, misses, leasts, letting = [], 0, [], [], 0
        for r in visits:
            lines = list(drain_lines(r))
            reads += len(lines)
            here = [at for at, _, _, v in lines if v == 'let-go']
            letting += bool(here)
            lets += here
            for _, least, read, _ in lines:
                leasts.append(least)
                if read > 1.25 * least:
                    misses.append((read / least, read - least))
        queue = [r['link_tally']['queueP50Ms'] for r in visits]
        out = f"{link:5} {arm} let-go {letting}/{len(visits)}"
        if lets:
            out += f" at {min(lets)/1e3:.2f}-{max(lets)/1e3:.2f} s"
        out += f" | reads {reads} misses {len(misses)}"
        if misses:
            out += f" at {min(m[0] for m in misses):.2f}-{max(m[0] for m in misses):.2f}x"
            out += f" ({min(m[1] for m in misses):.1f}-{max(m[1] for m in misses):.1f} ms over)"
        if leasts:
            out += f" | least {min(leasts):.1f}-{max(leasts):.1f} ms, margin {0.25 * st.median(leasts):.1f} ms"
        out += f" | queue p50 {min(queue):.0f}-{max(queue):.0f} ms"
        print(out)

def against_c(link, arm, key):
    c = {r['round']: r[key] for r in cells[(link, 'C')]}
    q = sorted((r['round'], r[key] / c[r['round']]) for r in cells[(link, arm)] if r['round'] in c)
    return [x for _, x in q]

for link, key in (('R2I', 'afterPauseMs'), ('R2I', 'fillMs'), ('K01', 'fillMs')):
    for arm in ('Q2', 'Q3'):
        x = against_c(link, arm, key)
        print(f"{link} {arm} {key} / C: median {st.median(x):.3f} ({min(x):.3f}-{max(x):.3f})"
              + (", slower every round" if min(x) > 1 else ""))
for arm in ('C', 'Q2', 'Q3'):
    print('K01', arm, 'round:fill ms[drain lines]',
          ' '.join(f"{r['round']}:{r['fillMs']:.0f}[{len(r['drain'])}]"
                   for r in sorted(cells[('K01', arm)], key=lambda r: r['round'])))
