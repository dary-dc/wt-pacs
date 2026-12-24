import json,gzip,glob,collections
R='lab/bbr-start/rows/trace/'
for cell in ['300-40-l1','1000-40-q10']:
 for arm in ['REL','FIX','REL-B','FIX-B']:
  sizes=collections.Counter(); n=0
  for f in glob.glob(f'{R}{cell}-2-r*-{arm}-[pj]*.cc.jsonl.gz'):
    c=[json.loads(l) for l in gzip.open(f,'rt')]; pl=0; cur=0; last=None
    for r in c:
      d=r['lost']-pl; pl=r['lost']
      if d>0:
        if last is not None and r['t_us']-last<=2000: cur+=d
        else:
          if cur: sizes[min(round(cur/1300),40)]+=1
          cur=d
        last=r['t_us']
    if cur: sizes[min(round(cur/1300),40)]+=1
    n+=1
  tot=sum(sizes.values()); one=sum(v for k,v in sizes.items() if k<=1)
  print(cell,arm,'visits',n,'loss events',tot,'per visit',round(tot/n,1),'1-pkt share',round(one/tot,2),'median pkts',sorted(sizes.elements())[tot//2])
