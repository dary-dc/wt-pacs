import json, statistics as st, sys
med=st.median
for f in sys.argv[1:]:
    rows=[json.loads(l) for l in open(f)]
    bad=[r for r in rows if r['failures'] or not all(r['exact'].values())]
    print(f, len(rows), 'bad', len(bad), 'pages', {r['page'] for r in rows}, 'seed', {r['seed'] for r in rows})
    for a in ('WT','WTs','WTf'):
        m=[r for r in rows if r['arm']==a]
        f0=[r['F0'] for r in m]
        ends=[r['start']['server']['end'] for r in m]
        past=[e for e in ends if e['mode']!='Startup']
        held=[e for e in past if e['window']<1_000_000]
        pf=sorted(r['F'] for r in m if r['kind']=='plain')
        J=[r['J'] for r in m if r['kind']=='jump']
        lost=[e['lost'] for e in ends]
        drops=[r['counters']['server->client'][1]['dropped'] for r in m]
        dn=[r['counters']['server->client'][0]['dropped'] for r in m]
        sent=[r['counters']['server->client'][1]['packets'] for r in m]
        print(f" {a} n{len(m)} late{sum(x>=350 for x in f0)} F0 {med(f0):.0f} ({min(f0):.0f}-{max(f0):.0f}) held{len(held)} past{len(past)} win {[round(e['window']/1e6,2) for e in past][:3]}.. min{min([e['window'] for e in past],default=0)/1e6:.2f} max{max([e['window'] for e in past],default=0)/1e6:.2f}"
              f" plainF {[round(x) for x in pf]} J med {med(J):.0f} ({min(J):.0f}-{max(J):.0f}) lost>0 {sum(x>0 for x in lost)} lostmed {med(lost)/1e6:.2f}MB tbfdrop med {med(drops)} netemdrop {med(dn)} delivered {med(r['deliveredBytes'] for r in m)/1e6:.1f}MB")
    by=[r['round'] for r in rows]; order=[(r['round'],r['arm'],r['kind']) for r in sorted(rows,key=lambda r:r['at'])]
    print(' order first 9', order[:9])
