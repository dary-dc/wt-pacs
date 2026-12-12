import json,sys,glob,statistics as st
rows={}
for f in sorted(glob.glob(sys.argv[1]+'/*/*/server.jsonl')):
    for l in open(f):
        try: r=json.loads(l)
        except: continue
        rows.setdefault(r['session_id'],{})[r['t_ms']]=r
big=[]
for s,d in rows.items():
    ts=sorted(d); b=d[ts[-1]]
    if b['sent_bytes']<=30e6: continue
    lost=b['lost_packets']; ev=b['congestion_events']
    prev=None; mx=0
    for t in ts:
        r=d[t]
        if prev: mx=max(mx,r['lost_packets']-prev['lost_packets'])
        else: mx=max(mx,r['lost_packets'])
        prev=r
    big.append((s,round(100*lost/b['sent_packets'],2),lost,ev,round(ev/max(1,lost),3),mx,st.median(d[t]['cwnd'] for t in ts)))
print('n>30MB',len(big))
lossy=[x for x in big if x[1]>=1]
print('with >=1% loss',len(lossy))
print('ev/lost range over lossy',min(x[4] for x in lossy),max(x[4] for x in lossy),'median',st.median(x[4] for x in lossy))
print('max lost in one row over lossy: min',min(x[5] for x in lossy),'max',max(x[5] for x in lossy))
print('loss% range',min(x[1] for x in big),max(x[1] for x in big))
for x in sorted(lossy,key=lambda x:x[4])[-5:]: print('hi ev/lost',x)
for x in sorted(lossy,key=lambda x:x[5])[:5]: print('lo burst',x)
