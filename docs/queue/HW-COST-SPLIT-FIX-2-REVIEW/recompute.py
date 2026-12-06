"""Re-derive the teximage dry run's software table and the mutants' shifts from the raw rows, independently of hwcost.mjs."""
import json, sys, statistics as st, os
D = sys.argv[1]
def rows(f):
    out = []
    for l in open(os.path.join(D, f)):
        x = json.loads(l)
        if x.get('kind') == 'round': out += x['rows']
    return out
def med(v):  # median, even count averaged
    return st.median(v)
def ols(pts):
    n = len(pts); mx = sum(p for p, _ in pts) / n; my = sum(m for _, m in pts) / n
    sxx = sum((p - mx) ** 2 for p, _ in pts); sxy = sum((p - mx) * (m - my) for p, m in pts)
    b = sxy / sxx; a = my - b * mx
    ss = sum((m - my) ** 2 for _, m in pts); r2 = 1 - sum((m - a - b * p) ** 2 for p, m in pts) / ss
    return a, b, r2
def points(R, arm, part):
    by = {}
    for r in R:
        if r['arm'] != arm or r.get('error'): continue
        mp = r['width'] * r['height'] / 1e6
        if part == 'first':
            if r['first']: by.setdefault(mp, []).append(r['output'])
        elif part == 'output':
            if not r['first']: by.setdefault(mp, []).append(r['output'])
        elif r.get('use') == part and r.get('useMs') is not None:
            by.setdefault(mp, []).append(r['useMs'])
    return by
def line(R, arm, part):
    by = points(R, arm, part)
    return {mp: med(v) for mp, v in sorted(by.items())}, ols([(mp, med(v)) for mp, v in by.items()]), {mp: len(v) for mp, v in by.items()}
def rounds(R, arm, part):
    a, b = [], []
    for k in sorted({r['round'] for r in R}):
        _, (ra, rb, _), _ = line([r for r in R if r['round'] == k], arm, part)
        a.append(ra); b.append(rb)
    return (min(a), max(a)), (min(b), max(b))
R = rows('hwcost-as-written.jsonl')
print('as-written, prefer-software')
for part in ['first', 'output', 'native', 'rgba', 'draw']:
    meds, (a, b, r2), n = line(R, 'prefer-software', part)
    (a0, a1), (b0, b1) = rounds(R, 'prefer-software', part)
    print(f"{part:7s}", ' '.join(f"{m:.1f}" for m in meds.values()), f"| a {a:.2f} b {b:.2f} r2 {r2:.3f} | rounds a {a0:.2f}-{a1:.2f} b {b0:.2f}-{b1:.2f} | n {sorted(set(n.values()))}")
ex = [r['exact'] for r in R if r['arm'] == 'prefer-software' and 'exact' in r]
fm = {}
for r in R:
    if r['arm'] == 'prefer-software' and r.get('format'): fm[r['format']] = fm.get(r['format'], 0) + 1
print('exact', sum(ex), 'of', len(ex), 'formats', fm, 'errors', sum(1 for r in R if r.get('error')),
      'useErrors', sum(1 for r in R if r.get('useError')))
for m, part in [('fixed', 'output'), ('pixels', 'output'), ('use', 'native'), ('use', 'output')]:
    R = rows(f'hwcost-{m}.jsonl')
    _, (a, b, _), _ = line(R, f'prefer-software~{m}', part)
    _, (a0, b0, _), _ = line(R, 'prefer-software', part)
    print(f"mutant {m}: {part} a {a - a0:+.2f} ms, b {b - b0:+.2f} ms/MP")
R = rows('hwcost-plane.jsonl')
for arm in ['prefer-software', 'prefer-software~plane']:
    ex = [r['exact'] for r in R if r['arm'] == arm and 'exact' in r]
    print('plane', arm, sum(ex), 'of', len(ex))
