"""ORDERED-LIST-ONLY-TRIAL-FIX-REVIEW: the fix's figures recomputed from the committed rows, independently."""
import json, statistics as st, sys
from collections import defaultdict
R = [json.loads(l) for l in open(sys.argv[1])]
T95 = {1: 12.71, 2: 4.30, 3: 3.18, 4: 2.78, 5: 2.57, 6: 2.45, 7: 2.36, 8: 2.31, 9: 2.26, 10: 2.23, 20: 2.09, 30: 2.04}
def ci(d):
    n = len(d)
    if n < 2: return (float('nan'),)*2
    t = next(v for k, v in sorted(T95.items()) if k >= n - 1) if n - 1 <= 30 else 1.96
    m, s = st.mean(d), st.stdev(d) / n ** .5
    return m - t * s, m + t * s
print("rows", len(R), "cwnd in path of every row:", all(isinstance(r.get('path'), dict) and 'cwnd' in r['path'] for r in R))
print("\n## VOID by link and arm (of 100), and by cell where over 1 in 4 of 10")
V = defaultdict(int); VC = defaultdict(int); N = defaultdict(int)
for r in R:
    V[(r['link'], r['arm'])] += r['void']; VC[(r['link'], r['cell'], r['arm'])] += r['void']; N[(r['link'], r['cell'], r['arm'])] += 1
for l in ['r40', 'r150', 'c725', 'c55', 'f230', 'f140']:
    print(l, {a: V[(l, a)] for a in 'T L6 L2'.split()}, "total", sum(V[(l, a)] for a in 'T L6 L2'.split()))
for k, v in sorted(VC.items()):
    if v * 4 > N[k]: print("  past 1 in 4:", k, v, "of", N[k])
def landed(r, k):
    a, w = r['stepAt'][k], r['steps'][k]
    return sum(1 for x in r['landed'] if a <= x['lastByte'] <= a + w + 1) if w is not None else None
print("\n## frames landed in each step's wait (count: waits ms), non-VOID visits")
for link, cell in [('c55', 'FLICK'), ('c55', 'JUMPS'), ('c725', 'FLICK'), ('c725', 'JUMPS'), ('f140', 'JUMPS'), ('r40', 'JUMPS')]:
    for arm in ['L6', 'L2']:
        vs = [r for r in R if r['link'] == link and r['cell'] == cell and r['arm'] == arm and not r['void']]
        for k in range(len(vs[0]['steps'])):
            g = defaultdict(list)
            for r in vs: g[landed(r, k)].append(r['steps'][k])
            print(f"{link} {cell} step{k+1} {arm} n={len(vs)}", {c: f"{len(w)}: {min(w):.0f}-{max(w):.0f}" for c, w in sorted(g.items(), key=lambda x: (x[0] is None, x[0]))})
print("\n## L6 - L2 per step, pairs by round (both non-VOID): median, 95% CI of the mean, verdict")
by = defaultdict(dict)
for r in R:
    if not r['void']: by[(r['link'], r['cell'])].setdefault(r['arm'], {})[r['round']] = r
for (link, cell), arms in sorted(by.items()):
    if 'L6' not in arms or 'L2' not in arms: continue
    rounds = sorted(set(arms['L6']) & set(arms['L2']))
    nsteps = len(next(iter(arms['L6'].values()))['steps'])
    for k in range(nsteps):
        d = [arms['L6'][i]['steps'][k] - arms['L2'][i]['steps'][k] for i in rounds if arms['L6'][i]['steps'][k] is not None and arms['L2'][i]['steps'][k] is not None]
        if not d: continue
        lo, hi = ci(d); v = 'LOSS' if lo > 0 else 'gain' if hi < 0 else 'same'
        print(f"{link} {cell} step{k+1}: n={len(d)} med {st.median(d):+.0f} [{lo:+.0f},{hi:+.0f}] {v}" + (f" per-round {[round(x) for x in d]}" if (link, cell) == ('r40', 'JUMPS') and k == 0 else ""))
print("\n## SMALL every frame viewable (ms, telemetry.allViewableMs), median by arm, n; L6-L2 paired")
for link in ['r40', 'r150', 'c725', 'c55', 'f230', 'f140']:
    arms = by[(link, 'SMALL')]
    med = {a: (round(st.median([r['telemetry']['allViewableMs'] for r in arms[a].values() if r['telemetry']['allViewableMs'] is not None])), len(arms[a])) for a in ['T', 'L6', 'L2']}
    rounds = sorted(set(arms['L6']) & set(arms['L2']))
    d = [arms['L6'][i]['telemetry']['allViewableMs'] - arms['L2'][i]['telemetry']['allViewableMs'] for i in rounds]
    lo, hi = ci(d)
    print(link, med, f"L6-L2 n={len(d)} med {st.median(d):+.0f} [{lo:+.0f},{hi:+.0f}]")
print("\n## derived: one frame of 2.15 MB at 103 Mbit/s = %.3f s; two at 230 Mbit/s = %.3f s" % (2.15e6 * 8 / 103e6, 2 * 2.15e6 * 8 / 230e6))
