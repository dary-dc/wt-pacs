import json, sys, statistics as st, os
root = sys.argv[1]
rows = [json.loads(l) for l in open(os.path.join(root, 'rows.jsonl'))]
def series(d, names):
    seen = {}; out = []
    for l in open(os.path.join(root, d, 'samples.jsonl')):
        s = json.loads(l)
        for p in s['procs']:
            if p['name'] not in names: continue
            seen[p['pid']] = (p['name'], max(p['ticks'], seen.get(p['pid'], ('', 0))[1]))
        out.append((s['t'], dict(seen)))
    return out
res = {}
for r in rows:
    if not r['counted']: continue
    d = f"{r['round']}-{r['arm']}"
    v = json.load(open(os.path.join(root, d, 'visit.json')))
    ser = series(d, set(r['names']))
    tot = [sum(t for _, t in s.values()) for _, s in ser]
    assert tot[-1] == r['cpu_ticks'], (d, tot[-1], r['cpu_ticks'])
    res[d] = (r, v, ser, tot)
    print(d, 'n', len(ser), 'fill', round(v['result']['page']['fillMs']) if 'page' in v['result'] else None,
          't1-t0 %.2f' % (r['t1'] - r['t0']),
          ' '.join('%.2f:%d' % (t - r['t0'], x) for (t, _), x in zip(ser, tot)))
json.dump({k: [r['round'], r['arm'], r['t0'], r['t1'], [[t, {str(p): v for p, v in s.items()}] for t, s in ser]] for k, (r, v, ser, tot) in res.items()}, open(sys.argv[2], 'w'))
