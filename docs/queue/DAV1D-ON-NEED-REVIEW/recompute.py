import json, re, math, statistics as st, sys
rows=[json.loads(l) for l in open(sys.argv[1])]
R={}
for r in rows: R[(r['round'],r['run']['route'],r['run']['id'],r['arm'])]=r['run']
rounds=sorted({k[0] for k in R}); ser=sorted({k[2] for k in R})
print('loads',len(rows),'per cell', {k:sum(1 for x in R if x[1:]==k) for k in sorted({x[1:] for x in R})}.values().__iter__().__next__())
miss=[k for k,v in R.items() if not v.get('firstPictureMs')]; print('no first picture',miss)
def fp(k,rt,s,a): return R[(k,rt,s,a)]['firstPictureMs']
for rt,fl in (('accepted',10),('refused',50)):
    aa=sorted(abs(fp(k,rt,s,'aa')-fp(k,rt,s,'a')) for k in rounds for s in ser)
    n=len(aa); nr=aa[math.ceil(0.9*n)-1]; lin=st.quantiles(aa,n=10,method='inclusive')[-1]
    T=max(fl,nr)
    print(rt,'A/A p90 nearest-rank',nr,'linear',round(lin,1),'n',n,'T',T)
    for s in ser:
        d=[fp(k,rt,s,'c')-fp(k,rt,s,'a') for k in rounds]
        print('  ',s,'median c-a',st.median(d),'all',d)
        for a in ('a','aa','c'):
            asks=[len(R[(k,rt,s,a)]['dav1dRequests']) if isinstance(R[(k,rt,s,a)]['dav1dRequests'],list) else R[(k,rt,s,a)]['dav1dRequests'] for k in rounds]
            byt={R[(k,rt,s,a)].get('dav1dBytes') for k in rounds}
            routes={re.search(r'routes: ([^·]*)',R[(k,rt,s,a)]['status']).group(1).strip() for k in rounds}
            print('     ',a,'asks',asks,'bytes',byt,'routes',routes)
for s in ser:
    u=lambda k,a:set(R[(k,'failed',s,a)]['unshown'])
    print('failed',s,[len(u(k,'c')^u(k,'a')) for k in rounds],[len(u(k,'aa')^u(k,'a')) for k in rounds],{tuple(sorted(u(k,a))) for k in rounds for a in ('a','aa','c')})
