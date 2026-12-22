import json,sys,itertools,statistics as st
from fractions import Fraction as F
rows=json.load(open(sys.argv[1]))
c={}
for r in rows:
    assert r["exact"]==r["frames"]
    a=r["variant"].split("-")[1]
    c.setdefault((r["set"],r.get("link"),r["throttle"]),{}).setdefault(r["round"],{})[a]=st.median(r["ms"])
def verdict(R):
    aa=sorted(x["parA"]/x["par"] for x in R)[1:-1]; m=st.median(x["cabi"]/x["par"] for x in R)
    return 1 if m>aa[-1] else -1 if m<aa[0] else 0
ps=[];pa=[];obs=[]
for k in sorted(c):
    R=[c[k][i] for i in sorted(c[k])]; assert len(R)==10
    obs.append(verdict(R))
    n=s=a=0
    for fl in itertools.product((0,1),repeat=10):
        v=verdict([dict(x,parA=x["cabi"],cabi=x["parA"]) if f else x for x,f in zip(R,fl)])
        n+=1;s+=v==1;a+=v!=0
    ps.append(F(s,n));pa.append(F(a,n))
print("cells",len(c),"obs slow",obs.count(1),"fast",obs.count(-1))
print("E slow %.4f  E either %.4f"%(float(sum(ps)),float(sum(pa))))
# exact Poisson-binomial P(>=2 slow)
d=[F(1)]
for p in ps:
    d=[ (d[i] if i<len(d) else 0)*(1-p) + (d[i-1]*p if i>0 else 0) for i in range(len(d)+1)]
print("exact P(>=2 slow) %.4f  P(>=3 resolved either) ..."%float(1-d[0]-d[1]))
d=[F(1)]
for p in pa:
    d=[ (d[i] if i<len(d) else 0)*(1-p) + (d[i-1]*p if i>0 else 0) for i in range(len(d)+1)]
print("exact P(>=3 resolved) %.4f"%float(1-d[0]-d[1]-d[2]))
