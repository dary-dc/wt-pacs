import json,re,sys,glob
run,res=sys.argv[1],sys.argv[2]
V=[];cur=None
for l in open(run):
    m=re.match(r'round=(\d+) arm=ts stamp t0=(\d+) t1=(\d+).*exit=(\d+)',l)
    if m: cur={'round':int(m[1]),'t0':int(m[2]),'t1':int(m[3]),'exit':int(m[4])};V.append(cur);continue
    if ' jump {' in l and cur: cur.update(json.loads(l.split('jump ',1)[1]))
for l in open(res+'/outage.jsonl'):
    c=json.loads(l); d=glob.glob(f"{res}/outage-{c['n']:02d}-*")[0]
    R=int(open(d+'/profile.csv').read().split('cleared,')[1].split(',')[0])
    A=int(open(d+'/profile.csv').read().split('applied,')[1].split(',')[0])
    rows=[json.loads(x) for x in open(d+'/server.jsonl') if x.strip()]
    after=sorted({r['unix_ms']-r['t_ms'] for r in rows if r['unix_ms']-r['t_ms']>=R})
    hit=[v for v in V if v['t0']<=A<=v['t1']]
    print(f"n={c['n']} L={c['length_s']} applied={A} R={R} hit_session={c['session']} next_session_after_R={(after[0]-R)/1000 if after else None}s")
    for v in hit:
        rel=lambda x:None if x is None else round((x-R)/1000,1)
        counted = v.get('haveBefore',0) and v.get('gapFromUtc') and v['gapFromUtc']-1000<=A<=v['gapToUtc']+1000
        print(f"   r{v['round']} visit [{rel(v['t0'])},{rel(v['t1'])}] rel R; fill {v.get('fillMs')} err {str(v.get('error'))[:70]} gap {v.get('gapMs')} [{rel(v.get('gapFromUtc'))},{rel(v.get('gapToUtc'))}] have {v.get('haveBefore')}->{v.get('have')}/{v.get('total')} counted={bool(counted)} resume-R(b)={rel(v.get('gapToUtc')) if not v.get('error') else None}")
