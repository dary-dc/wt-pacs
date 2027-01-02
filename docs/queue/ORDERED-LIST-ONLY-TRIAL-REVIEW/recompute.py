"""The reviewer's own reading of lists-only-against-today.jsonl: VOID as relay p99 > 1 ms, a step never shown as 15 s, paired by round, median and 95 % t-interval of the mean."""
import json,sys,re,statistics as st,collections,math
rows=[json.loads(l) for l in open(sys.argv[1])]
def p99(r):
    m=re.search(r"p99 ([\d.]+)",r['relay']); return float(m.group(1))
bad=[r for r in rows if (p99(r)>1.0)!=r['void']]
print("void field disagrees with p99>1:",len(bad))
vc=collections.Counter((r['link'],r['arm']) for r in rows if r['void'])
for l in ['r40','r150','c725','c55','f230','f140']: print(l, sum(vc[(l,a)] for a in 'T L6 L2'.split()), {a:vc[(l,a)] for a in ['T','L6','L2']})
print("rounds",sorted(collections.Counter(r['round'] for r in rows).items()))
print("arms",collections.Counter(r['arm'] for r in rows), "cells",collections.Counter(r['cell'] for r in rows))
# t critical
T={1:12.706,2:4.303,3:3.182,4:2.776,5:2.571,6:2.447,7:2.365,8:2.306,9:2.262,10:2.228}
V={}
for r in rows:
    if r['void']: continue
    steps=[(15000 if s is None else s) for s in r['steps']]
    if r['cell']=='SMALL': steps=steps+[r.get('allViewableMs') if r.get('allViewableMs') is not None else r['telemetry'].get('allViewableMs')]
    V[(r['link'],r['cell'],r['arm'],r['round'])]=steps
keys=sorted({(l,c) for (l,c,a,rd) in V})
def pair(l,c,a,b):
    res=[]
    rds=sorted({rd for (L,C,A,rd) in V if L==l and C==c})
    n=max(len(V[k]) for k in V if k[0]==l and k[1]==c)
    for i in range(n):
        d=[V[(l,c,a,rd)][i]-V[(l,c,b,rd)][i] for rd in rds if (l,c,a,rd) in V and (l,c,b,rd) in V and V[(l,c,a,rd)][i] is not None and V[(l,c,b,rd)][i] is not None]
        if len(d)<2: res.append((i,len(d),None));continue
        m=st.mean(d); s=st.stdev(d); h=T[len(d)-1]*s/math.sqrt(len(d))
        v='gain' if m+h<0 else 'loss' if m-h>0 else 'same'
        res.append((i,len(d),st.median(d),m-h,m+h,v))
    return res
def med(l,c,a,i):
    x=[V[k][i] for k in V if k[0]==l and k[1]==c and k[2]==a and V[k][i] is not None]; return st.median(x) if x else None
for l,c in keys:
    for a,b in [('L6','T'),('L2','T'),('L6','L2')]:
        for (i,n,*rest) in pair(l,c,a,b):
            if rest[0] is None: continue
            md,lo,hi,v=rest
            print(f"{l:5} {c:11} step{i} {a}-{b} n={n} med={md:+.0f} ci=[{lo:+.0f},{hi:+.0f}] {v}  arms {med(l,c,a,i):.0f}/{med(l,c,b,i):.0f}")
