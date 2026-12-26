import json,sys
out=sys.argv[1]
for v in ['open','plain','plain-three','open-three']:
    r=json.load(open(f'{out}/{v}/drags/rows.json'))['rows']
    ls=[(i,x['layout']) for i,x in enumerate(r) if 'layout' in x]
    stale=[(i,round(x['at'])) for i,x in enumerate(r) if 'layout' in x and x['layout']['width']<x['layout']['height'] and x['layout']['slider']['x1']>x['layout']['width']]
    print(f'## {v} stale-layout rows: {stale}')
    for a in map(json.loads,open(f'{out}/{v}/drags/arms.jsonl')):
        seg=r[a['rows'][0]:a['rows'][1]]
        mv=[x['moved'] for x in seg if 'moved' in x]
        last=mv[-1] if mv else None
        ptr=[x['pointer'][0] for x in seg if 'pointer' in x]
        ok= last is not None and abs(last-42)<=3
        print(f"{v:12} {a['mode']} {a['x'][0]:5} {a['source']:6} {a['pace']:<5} moved={len(mv):3} last={last} ptr_end={round(max(ptr)*2.625) if ptr else None} {'pass' if ok else 'fail'}")
