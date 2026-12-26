import json,sys,math,statistics as st,random
rows=[json.loads(l) for l in open(sys.argv[1]) if l.strip()]
def p95(v):
    v=sorted(v); return v[math.ceil(0.95*len(v))-1] if v else None
ph={}
for r in rows:
    pg=r['result']['page']; assert pg['painted']
    for p in pg['phases']:
        fr=p['frames']; pa=p['paints']
        sup=None
        if pa is not None:
            nxt=[next((i for i,f in enumerate(fr) if f>=t),len(fr)) for t in pa]
            sup=sum(1 for a,b in zip(nxt,nxt[1:]) if a==b)
        ph[(r['runtime'],r['round'],r['arm'],p['name'])]=dict(n=len(fr),g=p95(p['frameGaps']),held=round(sum(p['longGaps'])/p['span'],2),
            paints=None if pa is None else len(pa),pg=None if not pa or len(pa)<2 else p95([b-a for a,b in zip(pa,pa[1:])]),sup=sup,shown=p['shown'])
rng=lambda xs:f"{min(xs)}–{max(xs)}"
for arm in ['empty','still','viewer']:
    I=[v for k,v in ph.items() if k[2]==arm and k[3]=='idle']; S=[v for k,v in ph.items() if k[2]==arm and k[3]!='idle']
    out=[arm,len(S),rng([v['n'] for v in I]),rng([v['g'] for v in I]),rng([v['n'] for v in S]),rng([v['g'] for v in S]),rng([v['held'] for v in S])]
    if arm!='empty':
        out+= [rng([v['paints'] for v in S]), f"{sum(v['sup'] for v in S)} of {sum(v['paints'] for v in S)}", rng([v['shown'] for v in S])]
    print(*out)
# medians per runtime of scroll phases
for arm in ['empty','still','viewer']:
    meds=[]
    for rt in sorted({k[0] for k in ph}):
        for nm in ['wheel','slider']:
            meds.append(st.median([v['n'] for k,v in ph.items() if k[0]==rt and k[2]==arm and k[3]==nm]))
    print('median frames',arm,min(meds),max(meds))
mp=[]; ml=[]
for rt in sorted({k[0] for k in ph}):
    for nm in ['wheel','slider']:
        mp.append(st.median([v['pg'] for k,v in ph.items() if k[0]==rt and k[2]=='viewer' and k[3]==nm and v['pg']]))
        ml.append(st.median([v['g'] for k,v in ph.items() if k[0]==rt and k[2]=='viewer' and k[3]==nm]))
print('viewer medians paint p95',min(mp),max(mp),'loop p95',min(ml),max(ml))
d1=sorted(ph[k[:2]+('viewer',k[3])]['n']-ph[k]['n'] for k in ph if k[2]=='still' and k[3]!='idle')
d2=sorted(ph[k[:2]+('empty',k[3])]['n']-ph[k]['n'] for k in ph if k[2]=='still' and k[3]!='idle')
print('viewer-still',d1[0],d1[-1],'neg',sum(x<0 for x in d1),'pos',sum(x>0 for x in d1),'mid',d1[8],d1[9]); print('empty-still',d2[0],d2[-1],'neg',sum(x<0 for x in d2))
print('idle paints viewer', [v['paints'] for k,v in ph.items() if k[2]=='viewer' and k[3]=='idle'])
# order check
rts=sorted({r['runtime'] for r in rows}, key=lambda s:[int(x) for x in s.split('-')[1:]])
for r in rows[:6]: print(r['runtime'],r['round'],r['arm'],r['order'])
print(d1)
