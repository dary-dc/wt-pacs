import json,sys,random,statistics as st,collections as C
rows=[json.loads(l) for l in open(sys.argv[1]) if l.strip()]
print("rows",len(rows),"void",sum(r.get('void',False) for r in rows),"err",sum(1 for r in rows if r.get('error')))
cnt=C.Counter((r['form'],r['cell'],r['label']) for r in rows); 
for k in sorted(cnt): pass
rounds=C.defaultdict(set)
for r in rows: rounds[r['form']].add(r['round'])
print({f:(min(v),max(v),len(v)) for f,v in rounds.items()})
print("void by",C.Counter((r['label'],r['form']) for r in rows if r.get('void')))
# order: per form, round, cell sequence of labels
seqs=C.Counter()
byk=C.defaultdict(list)
for i,r in enumerate(rows): byk[(r['form'],r['round'],r['cell'])].append(r['label'])
print("orders",C.Counter(tuple(v) for v in byk.values()))
print("timestamps monotone",all(rows[i]['t']<=rows[i+1]['t'] for i in range(len(rows)-1)), rows[0]['t'], rows[-1]['t'])
good=[r for r in rows if not r.get('void') and not r.get('error')]
def med_boot(d,seed=7,B=10000):
    g=random.Random(seed); m=sorted(st.median(g.choices(d,k=len(d))) for _ in range(B)); return m[250],m[9749]
for f in ['DEEP18','LTE','CLEAN','LOSS']:
  for key,cell in (('xMs','X'),('jumpMs','XJ'),('linkBytes','XJ')):
    a={r['round']:r for r in good if r['form']==f and r['cell']==cell and r['label']=='PRS'}
    b={r['round']:r for r in good if r['form']==f and r['cell']==cell and r['label']=='PR'}
    ks=[k for k in a if k in b and a[k].get(key) is not None and b[k].get(key) is not None and (key!='linkBytes' or (a[k]['fillDone'] and b[k]['fillDone']))]
    d=[a[k][key]-b[k][key] for k in ks]; mr=st.median(b[k][key] for k in ks)
    lo,hi=med_boot(d)
    print(f,key,len(d),"PRmed %.0f"%mr,"d %.0f [%.0f,%.0f]"%(st.median(d),lo,hi),"margin %.0f"%(mr*.1))
  # XJ per byte needed
  for L in ['REL','PR','PRS']:
    v=[r['linkBytes'] for r in good if r['form']==f and r['cell']=='XJ' and r['label']==L and r['fillDone']]
    x=[r['linkBytes'] for r in good if r['form']==f and r['cell']=='X' and r['label']==L and r['fillDone']]
    ex=[r['exactUdpTxBytes'] for r in good if r['form']==f and r['cell']=='XJ' and r['label']==L]
    print("  ",L,"XJ link med %.0f /9670087 = %.2fx"%(st.median(v),st.median(v)/9670087),"X %.2fx"%(st.median(x)/9670087),"exact XJ med %.0f"%st.median(ex), "stops", C.Counter(r['exactStops'] for r in good if r['form']==f and r['cell']=='XJ' and r['label']==L))
