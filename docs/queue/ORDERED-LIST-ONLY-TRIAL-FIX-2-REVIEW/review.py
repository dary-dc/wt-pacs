import json, sys, statistics as st, collections
rows = [json.loads(l) for l in open(sys.argv[1])]
T975 = {1:12.706,2:4.303,3:3.182,4:2.776,5:2.571,6:2.447,7:2.365,8:2.306,9:2.262,10:2.228,11:2.201,12:2.179,13:2.160,14:2.145,15:2.131,16:2.120,17:2.110,18:2.101,19:2.093}
by = collections.defaultdict(dict)
for r in rows: by[(r['link'], r['cell'])].setdefault(r['arm'], {})[r['round']] = r
def step(r, k):
    v = r['steps'][k] if k < len(r['steps']) else None
    return 15000 if v is None else v
print('# VOID of rounds by cell and arm, cells with any arm >= 1/4')
for (l, c), arms in sorted(by.items()):
    v = {a: (sum(1 for r in arms[a].values() if r['void']), len(arms[a])) for a in ('T','L6','L2')}
    if any(n / t > 0.25 for n, t in v.values()):
        print(l, c, ' '.join(f'{a} {n}/{t}' for a, (n, t) in v.items()))
def pair(l, c, k, a, b):
    A, B = by[(l, c)][a], by[(l, c)][b]
    d = [step(A[i], k) - step(B[i], k) for i in sorted(A) if i in B and not A[i]['void'] and not B[i]['void']]
    if len(d) < 2: return len(d), None, None, None
    m, s = st.mean(d), st.stdev(d); h = T975[len(d)-1] * s / len(d) ** 0.5
    return len(d), st.median(d), round(m - h), round(m + h)
def med(l, c, k, a):
    return st.median(step(r, k) for r in by[(l, c)][a].values() if not r['void'])
for l, c, k in [('f230','FLICK',0), ('f140','NORMAL',0), ('f140','RETURN',1), ('c725','JUMPS',1), ('c725','JUMPS',2), ('c725','FLICK',0)]:
    print(l, c, k+1, 'med', [med(l, c, k, a) for a in ('T','L6','L2')],
          'L6-T', pair(l,c,k,'L6','T'), 'L2-T', pair(l,c,k,'L2','T'), 'L6-L2', pair(l,c,k,'L6','L2'))
print('# frames landed in each wait (lastByte in [stepAt, stepAt+step+1])')
for l, c, k in [('c725','FLICK',0), ('c725','JUMPS',1), ('c725','JUMPS',2)]:
    for a in ('L6','L2'):
        cnt = collections.Counter()
        for r in by[(l, c)][a].values():
            if r['void']: continue
            t0 = r['stepAt'][k]; t1 = t0 + step(r, k) + 1
            cnt[sum(1 for f in r['landed'] if t0 <= f['lastByte'] <= t1)] += 1
        print(l, c, k+1, a, dict(sorted(cnt.items())))
# f140 L6-L2 gains, all steps
print('# f140 L6-L2 by step')
for (l, c), arms in sorted(by.items()):
    if l != 'f140': continue
    n = max(len(r['steps']) for r in arms['T'].values())
    for k in range(n):
        p = pair(l, c, k, 'L6', 'L2')
        if p[2] is not None and (p[2] > 0 or p[3] < 0): print(c, k+1, p)
