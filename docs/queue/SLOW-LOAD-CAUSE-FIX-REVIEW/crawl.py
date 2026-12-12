import json,sys,glob
rows={}
for f in sorted(glob.glob(sys.argv[1]+'/*/*/server.jsonl')):
    for l in open(f):
        try: r=json.loads(l)
        except: continue
        rows.setdefault(r['session_id'],{})[r['t_ms']]=r
for s in (279,334):
    d=rows[s]; ts=sorted(d); p=None; withloss=0; n=0
    for t in ts:
        r=d[t]
        if p and t<=600000: n+=1; withloss+= (r['lost_packets']>p['lost_packets'])
        p=r
    print(s,'rows<=600s',n,'with loss',withloss)
# burst sessions: send rate in the max-loss row
for s,d in rows.items():
    ts=sorted(d); b=d[ts[-1]]
    if b['sent_bytes']<=30e6: continue
    best=None;p=None
    for t in ts:
        r=d[t]
        if p:
            dl=r['lost_packets']-p['lost_packets']; dsb=(r['sent_bytes']-p['sent_bytes'])*8/((t-p['t_ms'])/1000)/1e6
            if best is None or dl>best[0]: best=(dl,round(dsb,1))
        p=r
    if best: rows[s]['_b']=best
bs=[rows[s]['_b'] for s in rows if '_b' in rows[s]]
print('Mbit/s sent in max-loss second: min',min(x[1] for x in bs),'median',sorted(x[1] for x in bs)[len(bs)//2],'n',len(bs))
print('below 53:',sum(x[1]<53 for x in bs))
