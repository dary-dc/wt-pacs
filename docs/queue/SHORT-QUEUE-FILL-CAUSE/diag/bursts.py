import sys, collections
arr=[tuple(map(int,l.split())) for l in open(sys.argv[1])]
drops=[int(l.split()[0]) for l in open(sys.argv[2]) if 'overflow' in l]
big=[a for a in arr if a[2]>1000]
# bursts by true arrival time gap > 300us
bursts=[];cur=[big[0]]
for a in big[1:]:
    if a[1]-cur[-1][1] > 300_000: bursts.append(cur); cur=[a]
    else: cur.append(a)
bursts.append(cur)
sz=collections.Counter(len(b) for b in bursts)
print("bursts",len(bursts),"sizes",sorted(sz.items())[:25])
# per read batch (same now)
rb=collections.Counter(collections.Counter(a[0] for a in big).values())
print("read batches size dist",sorted(rb.items())[:20])
lag=sorted(a[1]-a[0] for a in big); print("read lag us p50 p99 max",lag[len(lag)//2]/1e3,lag[int(len(lag)*.99)]/1e3,lag[-1]/1e3)
# bursts containing a drop
ds=set(drops); 
hit=[b for b in bursts if any(a[0] in ds for a in b)]
print("bursts with drop",len(hit),"their sizes",collections.Counter(len(b) for b in hit).most_common(8))
# span of burst arrival (true) in us for those
print("spans us",[ (b[-1][1]-b[0][1])//1000 for b in hit[:15]])
