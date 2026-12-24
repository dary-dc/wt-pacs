import json,gzip,statistics as st,random,sys,collections
R='lab/bbr-start/rows/'
def gz(p):
    try: return [json.loads(l) for l in gzip.open(p,'rt') if l.strip()]
    except FileNotFoundError: return None
for cell in ['1000-40-q10','300-40-l1']:
    rows=[json.loads(l) for l in open(R+cell+'-run-2.jsonl')]
    print('==',cell,len(rows),'pages',set(r['page'] for r in rows),'seeds',set(r['seed'] for r in rows))
    ban=collections.Counter((r['arm'],[l for l in r['banner'].split('\n') if 'congestion' in l][0]) for r in rows); print(ban)
    order=collections.defaultdict(list)
    for r in sorted(rows,key=lambda r:r['at']): order[r['round']].append(r['arm'][:5]+'/'+r['kind'][0])
    for k in sorted(order): print(' r',k,' '.join(order[k]))
    print(' busiest',max(r['busiestCore'] for r in rows),'void',sum(bool(r.get('void')) for r in rows),'failures',sum(bool(r.get('failures')) for r in rows))
    A={}
    for arm in ['REL','FIX','REL-B','FIX-B']:
        vs=[r for r in rows if r['arm']==arm]
        rat=[];pr=0;minw=[]
        for r in vs:
            n=f"{cell}-2-r{r['round']}-{arm}-{r['kind']}"
            p=gz(R+'trace/'+n+'.path.jsonl.gz'); c=gz(R+'trace/'+n+'.cc.jsonl.gz')
            rat.append(p[-1]['sent_bytes']/r['deliveredBytes'])
            mw=min(x['window'] for x in c); minw.append(mw)
            pr+= (mw<=9600) if arm.endswith('-B') else any(x['mode']=='ProbeRtt' for x in c)
        f0=[r['F0'] for r in vs if r['kind']=='plain']; F=[r['F'] for r in vs if r['kind']=='plain']
        drops=[[q for q in r['counters']['server->client'] if q['qdisc']=='netem'][0]['dropped'] for r in vs]
        A[arm]=dict(f0=f0,F=F,rat=rat,drops=drops)
        print(f" {arm:6} n={len(vs)} late={sum(x>=350 for x in f0)}/{len(f0)} F0={st.median(f0):.0f} F={st.median(F):.0f} Fmax={max(F):.0f} ratio={st.median(rat):.3f} drops={st.median(drops)} probe={pr} minw_med={st.median(minw):.0f} minw_min={min(minw)}")
    rng=random.Random(7)
    for a,b in [('FIX-B','REL-B'),('FIX-B','REL'),('FIX','REL')]:
        d=sorted(st.median(rng.choices(A[a]['f0'],k=10))-st.median(rng.choices(A[b]['f0'],k=10)) for _ in range(20000))
        print(f"  {a} v {b}: dF0={st.median(A[a]['f0'])-st.median(A[b]['f0']):+.0f} CI=({d[500]:+.0f},{d[19499]:+.0f}) dratio={st.median(A[a]['rat'])-st.median(A[b]['rat']):+.3f} Fratio={st.median(A[a]['F'])/st.median(A[b]['F']):.3f}")
    for a,b in [('FIX-B','REL-B'),('FIX','REL')]:
        d=sorted(st.median(rng.choices(A[a]['rat'],k=20))-st.median(rng.choices(A[b]['rat'],k=20)) for _ in range(20000))
        print(f"  bytes {a}-{b}: {st.median(A[a]['rat'])-st.median(A[b]['rat']):+.3f} CI ({d[500]:+.3f},{d[19499]:+.3f})")
