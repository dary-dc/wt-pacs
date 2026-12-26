import json,sys,collections
rows=[json.loads(l) for l in open(sys.argv[1])]
d={(r['round'],r['link'],r['arm']):r for r in rows}
for l,f in (('K01','fillMs'),('K1','fillMs'),('R1','jumpMs'),('R2','jumpMs')):
    rs=[d[(k,l,'Q')][f]/d[(k,l,'C')][f] for k in range(6)]
    print(l,f,[round(x,2) for x in rs])
for k in range(6):
    q=d[(k,'K1','Q')]; print('K1 round',k,'prev',q['prev'],'Q fill',round(q['fillMs']),'C',round(d[(k,'K1','C')]['fillMs']),'lost',q['link_tally']['lost'],'deliv',q['link_tally']['delivered'])
k0=[r for r in rows if r['link']=='K0']
print('K0 fill range',round(min(r['fillMs'] for r in k0)),round(max(r['fillMs'] for r in k0)),'Mbit/s',sorted(round(r['arrivals']['bytes']*8/r['fillMs']/1000,1) for r in k0)[::5])
def L(r):
    t=r['link_tally']; dd=t['lost']+t['overflowed']+t['codel']; return dd/(t['delivered']+dd)
import statistics as st
for l in ('R1','R2','R1D','DEEP18','K1'):
    print(l,{a:round(st.median([L(d[(k,l,a)]) for k in range(6)])*100,2) for a in 'CBQ'})
