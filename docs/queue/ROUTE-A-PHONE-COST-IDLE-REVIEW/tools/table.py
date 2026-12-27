import json, statistics as st
S = json.load(open(__import__('sys').argv[1]))
arms = ['relay', 'own', 'chrome', 'compose']
def group(name):
    if 'sandboxed_process' in name: return 'renderer'
    if ':' in name or name.endswith('_zygote'): return 'other'
    return 'main'
def at(k, i):
    _, s = S[k][4][i]
    g = {'main': 0, 'renderer': 0, 'other': 0}
    for name, t in s.values(): g[group(name)] += t
    g['total'] = sum(g.values()); return g
def fmt(xs): return '%.2f (%.2f-%.2f)' % (st.median(xs) / 100, min(xs) / 100, max(xs) / 100)
names = {}
for k in S:
    for _, s in S[k][4]:
        for n, _ in s.values(): names.setdefault(S[k][1], set()).add(n)
for a in arms: print(a, sorted(names[a]))
for i, lab in ((2, 'index 2'), (-1, 'last')):
    print('==', lab)
    for a in arms:
        print(a, '  '.join(f'{g} {fmt([at(f"{r}-{a}", i)[g] for r in range(1, 8)])}' for g in ('main', 'renderer', 'other', 'total')))
    for x, y in (('relay', 'chrome'), ('relay', 'compose'), ('relay', 'own')):
        q = [at(f'{r}-{x}', i)['total'] / at(f'{r}-{y}', i)['total'] for r in range(1, 8)]
        print(x, '/', y, '%.2f (%.2f-%.2f)' % (st.median(q), min(q), max(q)), ' '.join('%.3f' % v for v in q))
print('== delta index2 -> last')
for a in arms:
    for g in ('main', 'renderer', 'other', 'total'):
        print(a, g, fmt([at(f'{r}-{a}', -1)[g] - at(f'{r}-{a}', 2)[g] for r in range(1, 8)]))
print('== index 1 ratios (a)/(c)', ' '.join('%.3f' % (at(f'{r}-relay', 1)['total'] / at(f'{r}-chrome', 1)['total']) for r in range(1, 8)))
for a in arms:
    print(a, 'idx1-t1', ' '.join('%+.2f' % (S[f'{r}-{a}'][4][1][0] - S[f'{r}-{a}'][3]) for r in range(1, 8)),
          '| idx2-t1', ' '.join('%+.2f' % (S[f'{r}-{a}'][4][2][0] - S[f'{r}-{a}'][3]) for r in range(1, 8)),
          '| idx2-t0', ' '.join('%.2f' % (S[f'{r}-{a}'][4][2][0] - S[f'{r}-{a}'][2]) for r in range(1, 8)),
          '| idx2-idx0', ' '.join('%.2f' % (S[f'{r}-{a}'][4][2][0] - S[f'{r}-{a}'][4][0][0]) for r in range(1, 8)))
