import json,re,sys
for l in open(sys.argv[1]):
    r=json.loads(l)
    if r['form']!=sys.argv[2] or r['label'] not in sys.argv[3].split(','): continue
    s=r.get('server') or {}
    ov=rl=se=None
    for u in r.get('udp',[]):
        m=re.search(r'udp :5433 client->server.*server->client sent (\d+) lost (\d+) overflowed (\d+)',u)
        if m: se,rl,ov=map(int,m.groups())
    print(r['round'],r['cell'],r['label'],'void' if r.get('void') else '', r.get('error','')[:30] if r.get('error') else '', f"fill {r.get('fillMs') or 0:.0f} jump {r.get('jumpMs') or 0:.0f}", f"tx {s.get('udp_tx_bytes',0)/1e6:.2f} lost {s.get('lost_bytes',0)/1e6:.2f} MB ce {s.get('congestion_events')} cwnd {s.get('cwnd',0)/1e3:.0f}k rtt {s.get('rtt_us',0)/1e3:.0f}ms", f"relay sent {se} rand {rl} over {ov}")
