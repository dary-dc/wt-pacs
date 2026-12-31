import json,ast,sys
L=lambda v: ast.literal_eval(v) if isinstance(v,str) else v
for l in open(sys.argv[1]):
    r=json.loads(l)
    if r['cell']!='FLICK' or r['link']!='r40' or r['arm'] not in ('D','DS') or '--loss 3 ' not in (r.get('loss') or ''): continue
    t0=r['gesturesAt']; land=[d for d in L(r['landed']) if d['lastByte']>t0][:2]
    a,b=land[0]['lastByte']-t0,land[1]['lastByte']-t0
    d=[(x-t0,y-t0,n) for x,y,n,*_ in L(r['drops'])]
    def cnt(lo,hi): return sum(n for x,y,n in d if lo<=x<hi)
    print(f"{r['arm']:2} {r['round']:3} stop {r['steps'][0]} f24 dur {b-a:4} | drops: flick..f15 end {cnt(0,a):4}, f24 first part {cnt(a,b-300):4}, f24 last 300 ms {cnt(b-300,b):3} ")
