"""The review's draw: twenty cells of features-by-theory.md, seeded. Run with the page's path (at f3249bc90)."""
import random, sys
L = open(sys.argv[1]).read().splitlines()
cells, hdr = [], None
for i, l in enumerate(L, 1):
    if not l.startswith('| '):
        hdr = None
        continue
    c = [x.strip() for x in l.strip().strip('|').split(' | ')]
    if c[0] in ('feature', 'want', 'link'):
        hdr = c
        continue
    if c[0].startswith('---') or hdr is None or i < 85:
        continue
    for h, v in zip(hdr[1:], c[1:]):
        if v.startswith('as ') or (v.startswith('none') and len(v) < 6):
            continue
        cells.append((i, c[0], h, v))
random.seed(20261226)
print(len(cells))
for x in random.sample(cells, 20):
    print(f"L{x[0]} {x[1]} [{x[2]}]: {x[3][:120]}")
