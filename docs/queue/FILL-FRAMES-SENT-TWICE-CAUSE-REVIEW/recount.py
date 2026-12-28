import re,sys,collections
log=sys.argv[1]
recv=collections.defaultdict(collections.Counter); asked=collections.defaultdict(set); heads=collections.defaultdict(collections.Counter); fills=collections.Counter()
for line in open(log):
    m=re.match(r'\S+ session (\d+) (.*)',line)
    if not m: continue
    s,rest=int(m[1]),m[2]
    if (x:=re.match(r'from the server: frame (\d+)$',rest)): recv[s][int(x[1])]+=1
    elif (x:=re.search(r'"op":"request_frame","frame":(\d+)',rest)): asked[s].add(int(x[1]))
    elif (x:=re.match(r'head of frame (\d+)',rest)): heads[s][int(x[1])]+=1
    if 'stream_frames' in rest: fills[s]+=1
tot=0; asked_tw=0; sess=0
for s in sorted(set(recv)|set(fills)):
    tw=[f for f,c in recv[s].items() if c>1]
    extra=sum(c-1 for c in recv[s].values() if c>1)
    tot+=len(tw); asked_tw+=sum(1 for f in tw if f in asked[s]); sess+=1
    if tw: print(s,'fills',fills[s],'twice',sorted(tw),'max',max(recv[s][f] for f in tw),'heads>1',sum(1 for c in heads[s].values() if c>1))
print('sessions',sess,'frames twice',tot,'of which asked',asked_tw)
