import re,sys
def load(f):
    d={};dpr=None
    for l in open(f):
        m=re.match(r'renderer .*DPR (\d)',l)
        if m: dpr=m.group(1);continue
        m=re.match(r'\s+(ok|FAIL|)\s+(.+?)\s{2,}(exact|fractional, reported|edge)\s+max \|Δ\| (\d+), ([\d.]+) %',l)
        if m: d[(dpr,m.group(2))]=(m.group(3),int(m.group(4)),float(m.group(5)),m.group(1))
    return d
a=load(sys.argv[1]);b=load(sys.argv[2])
kinds={}
for k in a: kinds[a[k][0]]=kinds.get(a[k][0],0)+1
print("cells",len(a),len(b),kinds, "fails", sum(v[3]=='FAIL' for v in a.values()), sum(v[3]=='FAIL' for v in b.values()))
fr=[k for k in a if a[k][0] not in('exact','edge')]
worse=[k for k in fr if b[k][1]>a[k][1]];better=[k for k in fr if b[k][1]<a[k][1]]
print("fractional",len(fr),"worse",len(worse),"better",len(better),"max a",max(a[k][1] for k in fr),"max b",max(b[k][1] for k in fr))
print("share worse", sum(b[k][2]>a[k][2] for k in fr), "share better", sum(b[k][2]<a[k][2] for k in fr))
for k in worse: print("WORSE",k,a[k],b[k])
for k in sorted(fr, key=lambda k:-a[k][1])[:8]: print(k,a[k][1:3],'->',b[k][1:3])
