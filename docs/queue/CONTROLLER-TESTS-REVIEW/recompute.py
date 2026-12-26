import json,statistics as st,sys,collections
rows=[json.loads(l) for l in open(sys.argv[1])]
print(len(rows), collections.Counter((r['link'],r['arm']) for r in rows).most_common(2), sum(1 for r in rows if r.get('error') or r.get('void')))
by=collections.defaultdict(list)
for r in rows: by[(r['link'],r['arm'])].append(r)
med=lambda xs: st.median(xs)
# round-paired ratios
def pair(link,f):
    c={r['round']:r for r in by[(link,'C')]}; b={r['round']:r for r in by[(link,'B')]}
    return sorted(round(f(c[k])/f(b[k]),2) for k in c)
for link in ['R1','R2','R1D','R2D','DEEP18','R1I','R2I','K01','K1']:
    C,B=by[(link,'C')],by[(link,'B')]
    s=lambda R,k: med([r[k] for r in R]) if R[0].get(k) is not None else None
    rat=lambda R: med([r['link_tally']['sentBytes']/r['arrivals']['bytes'] for r in R])
    recv=lambda R: [round(r['arrivals']['bytes']/1e6,2) for r in R]
    frames=lambda R: sorted(r['arrivals']['frames'] for r in R)
    # ratio against the round's smaller received bytes
    cr={r['round']:r for r in C}; br={r['round']:r for r in B}
    minr=lambda R,o: med([r['link_tally']['sentBytes']/min(r['arrivals']['bytes'],o[r['round']]['arrivals']['bytes']) for r in R])
    print(link,'jump',s(C,'jumpMs'),s(B,'jumpMs'),'fill',round(s(C,'fillMs')),round(s(B,'fillMs')),'pause',s(C,'afterPauseMs'),s(B,'afterPauseMs'),
      'ratio %.3f %.3f'%(rat(C),rat(B)),'ratio/min %.3f %.3f'%(minr(C,br),minr(B,cr)),'frames',frames(C),frames(B))
    if s(C,'jumpMs'): print('   pairs jump',pair(link,lambda r:r['jumpMs']),'fill',pair(link,lambda r:r['fillMs']))
    print('   fills C',[round(r['fillMs']) for r in C],'B',[round(r['fillMs']) for r in B], 'recvC',recv(C),'recvB',recv(B))
