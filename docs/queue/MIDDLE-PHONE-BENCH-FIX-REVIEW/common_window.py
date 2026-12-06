import json,sys,statistics as st
for fn in sys.argv[1:]:
    d=json.load(open(fn)); print(fn)
    for r in d['rows']:
        if not r['arm'].startswith('split') or r.get('drift'): continue
        sets={x['codec']:x for x in r['results']}
        start=max(x['t0'] for x in r['results'])
        stop=min(max(f['end'] for f in x['frames']) for x in r['results'])
        out=[]
        for c in ('view','htj2k'):
            x=sets[c]; n=sum(1 for f in x['frames'] if start<f['end']<=stop)
            own=1000/x['effectiveMs']; com=n*1000/(stop-start)
            # alternative: frames whose decode started and ended inside window
            n2=sum(1 for f in x['frames'] if f['start']>=start and f['end']<=stop)
            out.append(f"{c} own {own:.1f} common {com:.1f} ({n}) strict {n2*1000/(stop-start):.1f}")
        print(f" rep {r.get('rep')} {r['arm']} window {stop-start:.0f} ms gap {start-min(x['t0'] for x in r['results']):.0f}: "+'; '.join(out))
