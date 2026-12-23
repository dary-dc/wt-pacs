import json,statistics as st,sys
rows=json.load(open(sys.argv[1]))
V=[];[V.append(r['variant']) for r in rows if r['variant'] not in V]
R=sorted({r['rtt'] for r in rows})
def slope(ys):
    mx=sum(R)/len(R);my=sum(ys)/len(ys)
    return sum((x-mx)*(y-my) for x,y in zip(R,ys))/sum((x-mx)**2 for x in R)
def up(a): return sorted(a)[len(a)>>1]
ms=['tls','page','config','session','frame']
for v in V:
    out=[]
    for m in ms:
        g=[[r[m] for r in rows if r['variant']==v and r['rtt']==t] for t in R]
        out.append(f"{m} {slope([up(x) for x in g]):.2f}/{slope([st.median(x) for x in g]):.2f}")
    s=[slope([up([r[m] for r in rows if r['variant']==v and r['rtt']==t]) for t in R]) for m in ('session','config')]
    print(v, ' '.join(out), f"dial {s[0]-s[1]:.2f}", 'n', [sum(1 for r in rows if r['variant']==v and r['rtt']==t) for t in R], 'proto',{r['proto'] for r in rows if r['variant']==v})
base=V[0]
print('won vs',base,'(per rtt: wins/paired) session, dial')
for v in V[1:]:
    line=[]
    for t in R:
        b={r['round']:r for r in rows if r['variant']==base and r['rtt']==t}
        mine=[r for r in rows if r['variant']==v and r['rtt']==t and r['round'] in b]
        for key in ('tls','page','config','session','dial'):
            f=(lambda r:r['session']-r['config']) if key=='dial' else (lambda r,k=key:r[k])
            line.append(f"{t}:{key} {sum(f(r)<f(b[r['round']]) for r in mine)}/{len(mine)}")
    print(v,' '.join(line))
