"""Independent recomputation of exact-frames-under-loss.md §11 from the counted rows (reviewer's own code)."""
import json, statistics, sys, subprocess, collections
from pathlib import Path
D = Path(sys.argv[1]); OUT = Path(sys.argv[2]); OUT.mkdir(exist_ok=True)
AA = sys.argv[3]
rows = [json.loads(l) for f in sorted(D.glob('*-run-*.jsonl')) for l in f.read_text().splitlines() if l.strip()]
FILL = range(16)
def mine(r):
    lb = {int(k): v for k, v in r['lastByte'].items()}
    lim = r['end'] if r.get('timedOut') else None
    t = lambda i: lb.get(i, lim)
    m = {}
    if r['kind'] == 'plain':
        m['F'] = t(15)
        done, gaps = 0.0, []
        for i in FILL:
            if i not in lb: break
            now = max(done, lb[i])
            if i: gaps.append(now - done)
            done = now
        if r.get('timedOut') and len(gaps) < 15: gaps.append(r['end'] - done)
        m['G'] = max(gaps) if gaps else None
    else:
        a = r['askAt'] if r['askAt'] is not None else 0
        m['J'] = None if t(40) is None else t(40) - a
        fe = [t(i) for i in FILL]
        m['JF'] = None if None in fe else max(fe)
    return m
bad = 0
for r in rows:
    for k, v in mine(r).items():
        if v is None and r.get(k) is None: continue
        if r.get(k) is None or abs(v - r[k]) > 1e-6:
            bad += 1; print('MISMATCH', r['form'], r['run'], r['round'], r['arm'], r['kind'], k, v, r.get(k))
    r['_m'] = mine(r)
print('rows', len(rows), 'metric mismatches', bad)
print('pages', collections.Counter(r['page'] for r in rows), 'pilot', collections.Counter(r['pilot'] for r in rows))
print('void', sum(1 for r in rows if r.get('void') or r.get('crash')), 'timedOut', sum(1 for r in rows if r.get('timedOut')), 'failed', [(r['form'],r['run'],r['arm'],r['kind']) for r in rows if r.get('failed')])
print('browser', collections.Counter(r['browser'] for r in rows))
seeds = [r['seed'] for r in rows]; print('unique seeds', len(set(seeds)), 'of', len(seeds))
# counts per form/run/arm/kind
cnt = collections.Counter((r['form'], r['run'], r['arm'], r['kind']) for r in rows)
print('cells with !=10 rounds', [k for k, v in cnt.items() if v != 10])
forms = ['b3-150','r3-150','b1-150','r1-150','c150','b3-40','r3-40','b1-40','r1-40','c40']
ARMS = ["WT", "WT'", "WS", "H2", "H3"]
KIND = {'F':'plain','G':'plain','J':'jump','JF':'jump'}
def vec(fr, arm, met):
    d = {r['round']: r['_m'][met] for r in fr if r['arm']==arm and r['kind']==KIND[met]}
    return [d.get(k) for k in range(10)]
for form in forms:
    line = [form]
    for met in ['F','G','J']:
        med = lambda a: statistics.median(v for r in rows if r['form']==form and r['arm']==a and r['kind']==KIND[met] for v in [r['_m'][met]] if v is not None)/1000
        line.append(' / '.join(f'{med(a):.2f}' for a in ['WT','H2','H3','WS']))
    verd = []
    for met in ['F','G','J','JF']:
        ps = []
        for run in ['1','2']:
            fr = [r for r in rows if r['form']==form and r['run']==run]
            cells = {f'{form}/{met}/{a}': {'ref': vec(fr,'WT',met), 'aa': vec(fr,"WT'",met), 'arm': vec(fr,a,met)} for a in ['WS','H2','H3']}
            p = OUT/f'{form}.{met}.{run}.json'; p.write_text(json.dumps(cells)); ps.append(str(p))
        o = subprocess.run([sys.executable, AA, ps[0], '--bar', '0.05', '--confirm', ps[1]], capture_output=True, text=True, check=True).stdout
        v = {l.split(' ',1)[0].rsplit('/',1)[1]: json.loads(l.split(' ',1)[1])['verdict'] for l in o.splitlines()}
        ab = {'worse':'W','better':'B','tie':'T','not conclusive':'n','undecided':'u'}
        verd.append(' · '.join(ab.get(v[a], v[a]) for a in ['H2','H3','WS']))
        # median ratios by run
        rr = []
        for a in ['H2','H3','WS',"WT'"]:
            per = []
            for run in ['1','2']:
                fr = [r for r in rows if r['form']==form and r['run']==run]
                x = [b/w for w,b in zip(vec(fr,'WT',met), vec(fr,a,met)) if w and b is not None]
                per.append(f'{statistics.median(x):.3f}')
            rr.append(f'{a}:{"/".join(per)}')
        print('   ratio', form, met, ' '.join(rr))
    print('|', ' | '.join(line + verd), '|')
