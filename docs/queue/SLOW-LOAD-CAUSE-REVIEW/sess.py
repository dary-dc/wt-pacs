import json,sys,glob,statistics as st
rows={}
for f in sorted(glob.glob(sys.argv[1]+'/*/*/server.jsonl')):
    for l in open(f):
        try: r=json.loads(l)
        except: continue
        rows.setdefault(r['session_id'],{})[r['t_ms']]=dict(r,_f=f.split('/')[-3]+'/'+f.split('/')[-2])
out=[]
for s,d in rows.items():
    ts=sorted(d); a,b=d[ts[0]],d[ts[-1]]
    dur=(b['t_ms']-a['t_ms'])/1000 or 1
    sb=b['sent_bytes']; rate=(b['sent_bytes']-a['sent_bytes'])/dur
    loss=b['lost_packets']/max(1,b['sent_packets'])
    cw=st.median(d[t]['cwnd'] for t in ts)
    out.append((s,len(ts),a['t_ms']/1000,b['t_ms']/1000,b['closed'],sb,rate,loss,cw,st.median(d[t]['rtt_us'] for t in ts)/1000,min(d[t]['min_rtt_us'] for t in ts)/1000,a['_f'],b['_f']))
out.sort(key=lambda x:x[6])
print(len(out),'sessions')
print('sid rows t0 t1 closed sent_B rate_Bps loss med_cwnd med_rtt min_rtt first last')
for o in out[:8]: print(*[round(x,3) if isinstance(x,float) else x for x in o])
print('median rate of sessions with >=5 rows', st.median(o[6] for o in out if o[1]>=5), 'median cwnd', st.median(o[8] for o in out if o[1]>=5))
print('long (>120 s):',[ (o[0],o[3]-o[2]) for o in out if o[3]-o[2]>120])
