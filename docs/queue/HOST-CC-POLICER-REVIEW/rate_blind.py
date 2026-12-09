import json,glob,sys,statistics as st
root=sys.argv[1]; out={}
for d in sorted(glob.glob(root+'/slot-*')):
    arm=d.rsplit('-',1)[1]; sess={}
    for l in open(d+'/server.jsonl'):
        r=json.loads(l); sess.setdefault(r['session_id'],[]).append(r)
    for rows in sess.values():
        rows.sort(key=lambda r:r['t_ms'])
        if rows[-1]['sent_bytes']<1e6 or len(rows)<2: continue
        r0,r1=rows[0],rows[1]
        rate=(r1['sent_bytes']-r0['sent_bytes'])*8/((r1['t_ms']-r0['t_ms'])/1000)/1e6
        done=next(r['t_ms'] for r in rows if r['sent_bytes']>=rows[-1]['sent_bytes']*0.999)
        out.setdefault(arm,[]).append((rate,r0['t_ms'],r1['t_ms'],done,max(r['rtt_us'] for r in rows)/min(r['min_rtt_us'] for r in rows),rows[-1]['lost_packets']))
for arm,v in out.items():
    rates=[x[0] for x in v]
    print(arm,f"n {len(v)}; send rate between the first and second rows, Mbit/s: median {st.median(rates):.1f} min {min(rates):.1f} max {max(rates):.1f}; first row t {st.median(x[1] for x in v):.0f} ms, second {st.median(x[2] for x in v):.0f} ms; 99.9% sent by row t median {st.median(x[3] for x in v):.0f} ms")
    for x in v:
        if x[4]>1.2 or x[5]>0: print('   ',arm,'rtt ratio %.3f lost %d rate %.1f'%(x[4],x[5],x[0]))
