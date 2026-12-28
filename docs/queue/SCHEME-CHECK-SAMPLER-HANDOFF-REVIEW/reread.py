import sys, random, statistics
H=sys.argv[1]
R={}
for l in open(H+"/ticks.log"):
    f=l.split()
    if len(f)==3: R.setdefault(f[2],[]).append((float(f[0]),float(f[1])))
P=[tuple(map(float,l.split())) for l in open(H+"/probe.log") if len(l.split())==2]
def union(iv,x,y):
    iv=sorted((max(a,x),min(b,y)) for a,b in iv if b>x and a<y)
    tot=0;cur=None
    for a,b in iv:
        if cur is None or a>cur[1]:
            if cur: tot+=cur[1]-cur[0]
            cur=[a,b]
        else: cur[1]=max(cur[1],b)
    if cur: tot+=cur[1]-cur[0]
    return tot/(y-x)
def past_due(w,x,y): return union([(t-l,t) for t,l in w],x,y)
def not_asleep(w,x,y): return 1-union([(t-l-50,t-l) for t,l in w],x,y)
def ref(x,y): return union([(t-m,t) for t,m in R["stall"]],x,y)
def show(x,y):
    return "ref %.0f%% | thread due %.0f%% notasleep %.0f%% | task due %.0f%% notasleep %.0f%% | probe due %.0f%% notasleep %.0f%%"%tuple(100*v for v in (ref(x,y),past_due(R["thread"],x,y),not_asleep(R["thread"],x,y),past_due(R["task"],x,y),not_asleep(R["task"],x,y),past_due(P,x,y),not_asleep(P,x,y)))
for step in ("append_row","row_write"):
    s=[(t,m) for t,m in R[step] if m>=100]
    print(step,len(R[step]),"slow",len(s))
    for t,m in s: print(" ",step,m,int(t),show(t-m,t))
ap=[m for _,m in R["append_row"]]
print("append_row median",statistics.median(ap),">=10:",sum(m>=10 for m in ap), "top",sorted(ap)[-6:])
x0=max(R["stall"][0][0],R["thread"][0][0],R["task"][0][0],P[0][0]); y0=min(R["stall"][-1][0],R["thread"][-1][0],R["task"][-1][0],P[-1][0])-140
rg=random.Random(7); W=[rg.uniform(x0,y0) for _ in range(2000)]
for name,fn in (("ref",lambda x,y:ref(x,y)),("thread notasleep",lambda x,y:not_asleep(R["thread"],x,y)),("task notasleep",lambda x,y:not_asleep(R["task"],x,y)),("probe notasleep",lambda x,y:not_asleep(P,x,y)),("thread due",lambda x,y:past_due(R["thread"],x,y)),("probe due",lambda x,y:past_due(P,x,y))):
    v=[fn(x,x+140) for x in W]; print("base",name,"mean %.0f%% >=50%%: %.0f%%"%(100*statistics.mean(v),100*sum(a>=.5 for a in v)/len(v)))
print("thread late median",statistics.median(l for _,l in R["thread"]),"probe late median",statistics.median(l for _,l in P))
print("run span s",(y0-x0)/1000, "stall total share", sum(m for _,m in R["stall"])/(R["stall"][-1][0]-R["stall"][0][0]))
