import json,re,statistics as st,sys,collections as C
rows=[json.loads(l) for l in open(sys.argv[1])]
print('n',len(rows),'rounds',sorted({r['round'] for r in rows}),'congestion',C.Counter(r['congestion'] for r in rows),'void',sum(r['void'] for r in rows))
print('per arm/cell counts',C.Counter((r['label'],r['cell']) for r in rows).most_common(1),len(C.Counter((r['label'],r['cell']) for r in rows)))
print('ids',C.Counter(r['id'] for r in rows),'blackout by cell',C.Counter((r['cell'],r['blackout']) for r in rows))
def wait(r):
    return sum(r['steps']) if r['cell'] in('SCROLL','SIL17') else r['steps'][-1]
d=C.defaultdict(list);mb=C.defaultdict(list);ov=[];slow=C.Counter()
for r in rows:
    w=wait(r);d[r['label'],r['cell']].append(w);mb[r['label'],r['cell']].append(r['arrivals']['bytes']/1e6)
    o=int(re.search(r'server->client sent \d+ lost \d+ overflowed (\d+)',r['udp']).group(1));ov.append(o)
    if r['cell'] in('JUMP','JUMPMOVE') and w>=900: slow[r['label'],r['cell']]+=1
    lt=re.search(r'p99 ([\d.]+)',r['relay']).group(1)
for cell in ['SCROLL','SIL17','JUMP','JUMPMOVE']:
    n=st.median(d['N',cell]);n2=st.median(d['N2',cell]);fl=max(30,abs(n2-n))
    print(cell,'floor %.0f'%fl,' '.join('%s %.0f(%+.0f) %.1fMB'%(a,st.median(d[a,cell]),st.median(d[a,cell])-n,st.median(mb[a,cell])) for a in['N','N2','K2C','K2O']))
print('slow',dict(slow),'overflow max',max(ov),'median',st.median(ov))
# order per round/cell
o=C.defaultdict(list)
for r in rows:o[r['round'],r['cell']].append(r['label'])
print('cell order per round:',[ (k,v) for k,v in list(o.items())[:4]])
print('distinct orders',len({tuple(v) for v in o.values()}))
# JUMPMOVE move summed
for a in['N','N2','K2C','K2O']:
    print(a,'JUMPMOVE move sum',st.median(sum(r['steps'][:-1]) for r in rows if r['label']==a and r['cell']=='JUMPMOVE'), 'steps len',C.Counter(len(r['steps']) for r in rows if r['label']==a and r['cell']=='JUMPMOVE'))
