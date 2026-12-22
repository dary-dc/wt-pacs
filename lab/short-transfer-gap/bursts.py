#!/usr/bin/env python3
"""Each large transfer in a Chromium net log (over 400 kB of stream data in one session) as its round-trip bursts:
arrivals more than 40 ms apart start a new one; the acknowledgements Chromium sent over it.

  bursts.py NETLOG.json
"""
import json,sys,collections
d=json.load(open(sys.argv[1]))
types={v:k for k,v in d['constants']['logEventTypes'].items()}
st={v:k for k,v in d['constants']['logSourceType'].items()}
by=collections.defaultdict(list)
for e in d['events']:
    n=types[e['type']]
    if n in('QUIC_SESSION_PACKET_RECEIVED','QUIC_SESSION_ACK_FRAME_SENT','QUIC_SESSION_STREAM_FRAME_RECEIVED'):
        by[(st[e['source']['type']],e['source']['id'])].append((int(e['time']),n,e.get('params',{})))
for (kind,sid),evs in sorted(by.items()):
    data=[(t,p.get('length',0)) for t,n,p in evs if n=='QUIC_SESSION_STREAM_FRAME_RECEIVED' and p.get('length',0)>500]
    if sum(l for _,l in data)<400000: continue
    t0=data[0][0]; acks=sum(1 for t,n,p in evs if n=='QUIC_SESSION_ACK_FRAME_SENT' and t>=t0)
    pk=sum(1 for t,n,p in evs if n=='QUIC_SESSION_PACKET_RECEIVED' and t>=t0)
    # bursts: group arrivals separated by >40ms gaps
    bursts=[];cur=[data[0]]
    for a in data[1:]:
        if a[0]-cur[-1][0]>40: bursts.append(cur);cur=[a]
        else: cur.append(a)
    bursts.append(cur)
    print(kind[:6],sid,'span',data[-1][0]-t0,'ms pkts',pk,'acks',acks, ' bursts(start ms:kB):',' '.join(f"{b[0][0]-t0}:{sum(l for _,l in b)/1000:.0f}" for b in bursts))
