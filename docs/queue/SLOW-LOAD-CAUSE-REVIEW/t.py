import json,sys,glob
rows={}
for f in sorted(glob.glob(sys.argv[1]+'/*/*/server.jsonl')):
    for l in open(f):
        r=json.loads(l); rows.setdefault(r['session_id'],{})[r['t_ms']]=r
cuts={'c2':(1796967641972,1796967942259),'c4':(1796969303284,1796969603770)}
for s in (279,334):
    d=rows[s]; ts=sorted(d); first=d[ts[0]]
    opened=first['unix_ms']-first['t_ms']
    last_inc=max(t for i,t in enumerate(ts[1:],1) if d[t]['sent_bytes']-d[ts[i-1]]['sent_bytes']>2000)
    print(s,'first row unix',first['unix_ms'],'opened~',opened,'after back c2',(opened-cuts['c2'][1])/1000,'c4',(opened-cuts['c4'][1])/1000,
      'last >2kB/s row t',last_inc/1000,'closed row t',ts[-1]/1000,'gap',(ts[-1]-last_inc)/1000)
for s in (278,280,333,335,317,318):
    if s in rows:
        d=rows[s]; ts=sorted(d); b=d[ts[-1]]
        print(s,'rows',len(ts),'t',ts[0]/1000,ts[-1]/1000,'MB',b['sent_bytes']/1e6,'closed',b['closed'], 'loss%',round(100*b['lost_packets']/b['sent_packets'],2))
# fast high-loss sessions: did they span a cut?
for s in (326,209,251,321):
    d=rows[s]; ts=sorted(d); a=d[ts[0]]['unix_ms']; b=d[ts[-1]]['unix_ms']
    span=[k for k,(c,bk) in cuts.items() if a<bk and b>c]
    big=max((d[t]['lost_packets']-d[ts[i-1]]['lost_packets'],t) for i,t in enumerate(ts[1:],1))
    print(s,'unix',a,b,'spans cut',span,'max loss in one row',big)
