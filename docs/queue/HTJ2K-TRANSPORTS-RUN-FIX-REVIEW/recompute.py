"""HTJ2K-TRANSPORTS-RUN-FIX-REVIEW: the fixed page's figures recomputed from the counted rows (reviewer's own code; ratios paired by round, as summary.py)."""
import json,glob,statistics as st,collections,sys
rows=[json.loads(l) for f in sorted(glob.glob(sys.argv[1]+'/*-run-*.jsonl')) for l in open(f) if l.strip()]
RUNS=('1','2')
for r in rows:
    if r.get('failed') or r.get('timedOut'): print('FAIL', r['form'],r['run'],r['arm'],r['kind'],{k:r.get(k) for k in ['F','G','J','JF','limitMs']})
forms=sorted({r['form'] for r in rows})
def val(r,m):
    v=r.get(m); return r['limitMs'] if v is None else v
g=collections.defaultdict(list)
for r in rows:
    for m in ('F','G') if r['kind']=='plain' else ('J','JF'):
        g[(r['form'],r['run'],r['arm'],m)].append(val(r,m))
byr={}
for r in rows:
    for m in ('F','G') if r['kind']=='plain' else ('J','JF'):
        byr[(r['form'],r['run'],r['arm'],m,r['round'])]=val(r,m)
rat={}
for (f,run,a,m),v in g.items():
    if a=='WT': continue
    x=[byr[(f,run,a,m,k)]/byr[(f,run,'WT',m,k)] for k in range(10) if (f,run,'WT',m,k) in byr and (f,run,a,m,k) in byr]
    rat[(f,run,a,m)]=st.median(x)
def rng(sel):
    xs=[v for k,v in rat.items() if sel(k)]; return f'{min(xs):.3f}-{max(xs):.3f} n={len(xs)}'
is150=lambda f:f.endswith('150')
for a in ['H2','WS','H3']:
    for m in ['F','G','J','JF']:
        print(a,m,'40:',rng(lambda k:k[2]==a and k[3]==m and not is150(k[0])),'150:',rng(lambda k:k[2]==a and k[3]==m and is150(k[0])),'r3-150:',rng(lambda k:k[2]==a and k[3]==m and k[0]=='r3-150'))
print('HTTP J', rng(lambda k:k[2] in('H2','H3') and k[3]=='J'), 'JF all http', rng(lambda k:k[2] in('H2','H3','WS') and k[3]=='JF'))
for a in ['H2','H3']:
    for m in ['F','G']:
        print(a,m,' '.join(f"{f}/{r}:{rat[(f,r,a,m)]:.3f}" for f in forms for r in RUNS))
print('WS J',' '.join(f"{f}/{r}:{rat[(f,r,'WS','J')]:.3f}" for f in forms for r in RUNS))
print('H2 G outside 0.90-1.10:', sum(1 for f in forms for r in RUNS if not 0.9<=rat[(f,r,'H2','G')]<=1.1))
# overflow
QUIC={'WT',"WT'",'H3'}
for grp,arms in (('QUIC',QUIC),('TCP',{'H2','WS'})):
  for f in forms:
    sel=[r for r in rows if r['form']==f and r['arm'] in arms]
    def sh(r):
        s=r['relay']['server->client']; off=s['sent']+s['lost']+s['overflowed']; return s["overflowed"]/off if off else None
    big=sum(1 for r in sel if r['relay']['server->client']['overflowed']>5000)/len(sel)
    pl=[r['relay']['server->client'] for r in sel if r['kind']=='plain']
    cs=sum(r['relay']['client->server']['overflowed'] for r in sel)
    print(grp,f,f'>5000 {big:.3f} medshare {st.median(x for x in map(sh,sel) if x is not None):.3f} plain ovf med {st.median(p["overflowed"] for p in pl):.0f} sent med {st.median(p["sent"] for p in pl):.0f} c2s {cs}')
for f in forms:
    if is150(f): 
        w=[r for r in rows if r['form']==f and r['arm']=='WT' and r['kind']=='jump']
        print(f,'WT jump all ovf>5000', all(r['relay']['server->client']['overflowed']>5000 for r in w)); continue
    w=[r for r in rows if r['form']==f and r['arm']=='WT' and r['kind']=='jump']
    o=[val(r,'J') for r in w if r['relay']['server->client']['overflowed']>5000]; n=[val(r,'J') for r in w if r['relay']['server->client']['overflowed']<=5000]
    print(f,'WT J ovf',len(o),o and round(st.median(o)/1000,3),'no',len(n),n and round(st.median(n)/1000,3))
for a in ['WT','H2']:
    w=[r['gaps'] for r in rows if r['form']=='c150' and r['arm']==a and r['kind']=='plain']
    meds=[st.median(x[i] for x in w if len(x)>i)/1000 for i in range(15)]
    print('c150 gaps',a,' '.join(f'{m:.2f}' for m in meds))
for f in forms:
  for a in ['WT','H2','H3','WS']:
    pass
for m in ['F','G','J']:
  for f in forms:
    print(m,f,' / '.join(f"{st.median(g[(f,'1',a,m)]+g[(f,'2',a,m)])/1000:.2f}" for a in ['WT','H2','H3','WS']))
# G at 150 ranges for H3 and WT; TCP G ratio 150
print('H3 G150 med', [round(st.median(g[(f,RUNS[0],'H3',"G")]+g[(f,RUNS[1],'H3','G')])/1000,2) for f in forms if is150(f)])
print('WT G150 med', [round(st.median(g[(f,RUNS[0],'WT',"G")]+g[(f,RUNS[1],'WT','G')])/1000,2) for f in forms if is150(f)])
print('TCP G 150', rng(lambda k:k[2] in('H2','WS') and k[3]=='G' and is150(k[0])))
print('H2H3 J abs', min(st.median(g[(f,RUNS[0],a,"J")]+g[(f,RUNS[1],a,'J')]) for f in forms for a in('H2','H3')), max(st.median(g[(f,RUNS[0],a,"J")]+g[(f,RUNS[1],a,'J')]) for f in forms for a in('H2','H3')))
