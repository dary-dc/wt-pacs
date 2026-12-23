import sys,glob,os,collections
root=sys.argv[1]
out=[]
for d in sorted(glob.glob(f"{root}/k*/*/*-*/")):
    k,cell,run=d.rstrip('/').split('/')[-3:]
    r,arm=run.split('-',1)
    due={};last={};asks=collections.defaultdict(list);loss=None
    for line in open(d+'rows.tsv').read().splitlines()[1:]:
        t,ev,fr,b,note=line.split('\t')
        t=int(t)
        if ev=='due': due[int(fr)]=t
        elif ev=='last_byte': last[int(fr)]=max(last.get(int(fr),0),t)
        elif ev=='ask': asks[int(fr)].append((t,note))
        elif ev=='netlink' and note=='del_addr' and loss is None: loss=t
    sw=open(d+'switch.tsv').read()
    ok='end' in sw and all(f in last for f in due)
    late=[(f,(last[f]-due[f])/1e6) for f in due if f in last and last[f]>due[f]]
    a4=asks[4][0][0]; phi=(loss-a4)/1e6
    owed=len(asks[4])>1 or last[4]>loss
    W=(last[4]-loss)/1e6 if owed else None
    Tw=(last[4]-a4)/1e6
    slack=(due[4]-last[4])/1e6
    out.append((k,cell,arm,int(r),phi,owed,W,Tw,slack,late,ok, len(asks[4])))
for o in out: print(*[f"{x:.4f}" if isinstance(x,float) else x for x in o],sep='\t')
