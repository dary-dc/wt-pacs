import json,glob,os,sys,statistics as st
root=sys.argv[1]
agg={}
for d in sorted(glob.glob(root+'/slot-*')):
    arm=d.rsplit('-',1)[1]
    sess={}
    for l in open(d+'/server.jsonl'):
        r=json.loads(l); sess.setdefault(r['session_id'],[]).append(r)
    a=agg.setdefault(arm,dict(sessions=0,fills=0,pk=0,lost=0,ce=0,b1=[],sizes=[],rttratio=[],minrtt=[],dropped=0))
    for sid,rows in sess.items():
        rows.sort(key=lambda r:r['t_ms']); last=rows[-1]
        a['sessions']+=1; a['pk']+=last['sent_packets']; a['lost']+=last['lost_packets']; a['ce']+=last['congestion_events']
        a['dropped']+=sum(r.get('dropped_since_last',0) for r in rows)
        if last['sent_bytes']>1e6:
            a['fills']+=1; a['sizes'].append(last['sent_bytes'])
            a['b1'].append(rows[0]['sent_bytes'] if rows[0]['t_ms']<=1100 else None)
            a['rttratio'].append(max(r['rtt_us'] for r in rows)/min(r['min_rtt_us'] for r in rows))
            a['minrtt'].append(rows[-1]['min_rtt_us'])
for arm,a in agg.items():
    b1=[x for x in a['b1'] if x is not None]
    print(arm,f"sessions {a['sessions']} fills(>1MB) {a['fills']} packets {a['pk']} lost {a['lost']} congestion_events {a['ce']} dropped_rows {a['dropped']}",
      f"fill bytes median {st.median(a['sizes']):.0f} [{min(a['sizes'])},{max(a['sizes'])}]",
      f"sent at first row (<=1.1 s) median {st.median(b1)/1e6:.2f} MB (n={len(b1)})",
      f"peak rtt/min rtt max {max(a['rttratio']):.3f} median {st.median(a['rttratio']):.3f}; min rtt median {st.median(a['minrtt'])/1000:.0f} ms")
