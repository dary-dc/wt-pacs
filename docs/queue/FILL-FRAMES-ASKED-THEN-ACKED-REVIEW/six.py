import re,sys,datetime
d=sys.argv[1]
six=[(3,7),(14,3),(16,5),(16,6),(17,6),(22,11)]
vis={int(l.split()[0]):(int(l.split()[2]),int(l.split()[3])) for l in open(d+'/visits.txt')}
rel=[l.split(' ',3) for l in open(d+'/host/relay.log')]
def ts(l):
    m=re.match(r'(\S+)Z',l); return datetime.datetime.fromisoformat(m[1]).replace(tzinfo=datetime.timezone.utc).timestamp()
for v,f in six:
    a,b=vis[v]; ss={str(s) for s in range(a,b+1)}
    R=[(float(t),rest.strip()) for t,_,s,rest in rel if s in ss]
    ask=min(t for t,r in R if f'"op":"request_frame","frame":{f}}}' in r)
    whole=[t for t,r in R if r==f'from the server: frame {f}']
    srv=[(ts(l),l) for l in open(f'{d}/host/server-{v}.out') if re.search(r'ask (written|ranked up|answered)',l)]
    after=[(t,l) for t,l in srv if t>ask]
    nxt=after[0][0]
    own=[t for t,l in after if re.search(rf'frame={f}\b',l)][0]
    sec=lambda t: f'{t%60:06.3f}'
    print(v,f,'ask',sec(ask),'whole',[sec(w) for w in whole],'next',sec(nxt),'own',sec(own),'wait',round(own-ask,3))
