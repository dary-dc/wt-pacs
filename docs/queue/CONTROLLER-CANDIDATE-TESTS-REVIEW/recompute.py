import json,sys,statistics as st,collections
rows=[json.loads(l) for l in open(sys.argv[1])]
print(len(rows), "rows; err/void:", [(r['round'],r['link'],r['arm']) for r in rows if r.get('error') or r.get('void')])
c=[r for r in rows if not r.get('error') and not r.get('void')]
g=collections.defaultdict(list)
for r in c: g[(r['link'],r['arm'])].append(r)
print({k:len(v) for k,v in g.items() if len(v)!=6})
def L(r):
    t=r['link_tally']; d=t['lost']+t['overflowed']+t['codel']; return d/(t['delivered']+d)
k0all=st.median([r['fillMs'] for r in c if r['link']=='K0'])
print("K0 all-visits median", round(k0all), "per arm", {a:round(st.median([r['fillMs'] for r in g[('K0',a)]])) for a in 'CBQ'})
for l in ('K01','K1'):
    q=[r['fillMs'] for r in g[(l,'Q')]]; print(l, "Q fills", sorted(round(x) for x in q), "median", round(st.median(q)), "ratio", round(st.median(q)/k0all,2),
      "C", round(st.median([r['fillMs'] for r in g[(l,'C')]])), "B", round(st.median([r['fillMs'] for r in g[(l,'B')]])))
for l in ('P50','P30'):
    for a in 'CBQ':
        x=[L(r) for r in g[(l,a)]]; print(l,a,"loss % median",round(st.median(x)*100,2), sorted(round(v*100,2) for v in x), "fill", round(st.median([r['fillMs'] for r in g[(l,a)]])))
for l in ('R1','R2','R1D','R2D','DEEP18'):
    q=st.median([r['jumpMs'] for r in g[(l,'Q')]]); cc=st.median([r['jumpMs'] for r in g[(l,'C')]])
    qf=st.median([r['fillMs'] for r in g[(l,'Q')]]); cf=st.median([r['fillMs'] for r in g[(l,'C')]])
    print(l,"jump Q/C",round(q/cc,3),"fill Q/C",round(qf/cf,3))
for l in ('R1I','R2I'):
    print(l,{a:round(st.median([r['afterPauseMs'] for r in g[(l,a)]])) for a in 'CBQ'})
# order check: positions per arm per round
pos=collections.Counter()
for rd in range(6):
  for l in set(r['link'] for r in rows):
    seq=[r['arm'] for r in sorted([r for r in rows if r['round']==rd and r['link']==l],key=lambda r:r['t'])]
    for i,a in enumerate(seq): pos[(a,i)]+=1
print("arm-position counts", dict(pos))
