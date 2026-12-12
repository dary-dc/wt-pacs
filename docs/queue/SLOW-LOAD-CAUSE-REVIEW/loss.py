import json,sys,glob,statistics as st
rows={}
for f in sorted(glob.glob(sys.argv[1]+'/*/*/server.jsonl')):
    for l in open(f):
        try: r=json.loads(l)
        except: continue
        rows.setdefault(r['session_id'],{})[r['t_ms']]=r
print('sid sent_MB loss% events ev/lost  loss%_after_first5s  events_after5s  cwnd_med_after5s  first_row_loss')
res=[]
for s,d in rows.items():
    ts=sorted(d); b=d[ts[-1]]
    if b['sent_bytes']<5e6: continue
    a5=next((d[t] for t in ts if t>=5000),None)
    if not a5: continue
    lp=(b['lost_packets']-a5['lost_packets'])/max(1,b['sent_packets']-a5['sent_packets'])
    ev=b['congestion_events']-a5['congestion_events']
    cw=st.median(d[t]['cwnd'] for t in ts if t>=5000)
    res.append((s,b['sent_bytes']/1e6,100*b['lost_packets']/b['sent_packets'],b['congestion_events'],b['congestion_events']/max(1,b['lost_packets']),100*lp,ev,cw,(d[ts[0]]['lost_packets'],d[ts[0]]['sent_packets'],ts[0])))
res.sort(key=lambda x:-x[5])
for r in res[:10]: print(*[round(x,3) if isinstance(x,float) else x for x in r])
print('n',len(res),'median ev/lost',st.median(r[4] for r in res),'median loss after 5s %',st.median(r[5] for r in res))
