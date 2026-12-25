"""pairs_read.py DIR: A4's rerun read by pairs (web view over Chrome: loads 2/1, 3/4, 6/5) by the amended rule of 2026-12-25"""
import json,statistics,sys
A=['chrome','webview','webview','chrome','chrome','webview']; L=[json.load(open(f'{sys.argv[1]}/{k}/1-{a}.json')) for k,a in enumerate(A,1)]
R=[l['bench']['reading']['codecs'] for l in L]
print('isolated',[l['isolated'] for l in L])
for codec in ('htj2k','view'):
    e=[r[codec]['effectiveMs'] for r in R]
    for k,a in enumerate(A): print(f"{codec:6} load {k+1} {a:8}",{n:round(v,1) for n,v in e[k].items()},'saturation',R[k][codec]['saturation'],'drift',{n:round(v['ratio'],2) for n,v in R[k][codec]['drift'].items()})
    m={}
    for n in e[0]:
        q=[e[w][n]/e[c][n] for w,c in((1,0),(2,3),(5,4))]; m[n]=statistics.median(q); print(f"{codec:6} at {n}: pairs",[round(x,3) for x in q],'median',round(m[n],3))
    sat=[R[c][codec]['saturation'] for c in(0,3,4)]; s={str(x) if x else '4' for x in sat}
    at=s.pop() if len(s)==1 else None
    out='tie' if all(abs(v-1)<=.10 for v in m.values()) else 'read by hand: Chrome saturates at '+str(sat) if at is None else f'gap at {at}' if m[at]>1.10 else 'undecided'
    print(f"{codec}: {out}; Chrome's saturation {sat}, web view's {[R[w][codec]['saturation'] for w in(1,2,5)]}"+(', no saturation up to 4' if not any(sat) else ''))
