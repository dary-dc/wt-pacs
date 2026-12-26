import csv, sys, statistics as st, math
rows=list(csv.DictReader(open(sys.argv[1]),delimiter='\t'))
F=lambda r,k: float(r[k])
def get(label,arm,k): return {r['round']:F(r,k) for r in rows if r['label']==label and r['arm']==arm}
print("n rows",len(rows))
bad=[]
for r in rows:
    h,m=int(r['hits']),int(r['misses']); ms=m/(h+m) if h+m else 0
    ring_arm=r['arm'] in('A4','A5','A5aa'); slots=4 if r['arm'] in('A3','A5','A5aa') else 1
    sess=int(r['label'][1:])
    if r['arm']!='A2' and ms<1.0: bad.append((r['label'],r['arm'],r['round'],'miss',ms))
    if int(r['rings'])!=(sess if ring_arm else 0): bad.append((r['label'],r['arm'],r['round'],'rings',r['rings']))
    if int(r['named'])>slots: bad.append((r['label'],r['arm'],r['round'],'named',r['named']))
print("left out:",bad)
labels=sorted({r['label'] for r in rows},key=lambda x:int(x[1:]))
arms=['A1','A1aa','A2','A3','A4','A5','A5aa']
for L in labels:
    for a in arms:
        rs=[r for r in rows if r['label']==L and r['arm']==a]
        su=[F(r,'cpu_ns_per_ask')*F(r,'asks')/F(r,'wall_ns')/F(r,'server_cores') for r in rs]
        cu=[F(r,'client_cpu_ns')/F(r,'wall_ns')/F(r,'client_cores') for r in rs]
        print(L,a,len(rs),"p50 %.2f p99 %.1f cpu %.0f thr %s su %.2f-%.2f cu %.2f-%.2f"%(st.median(F(r,'p50_ns') for r in rs)/1e6,st.median(F(r,'p99_ns') for r in rs)/1e6,st.median(F(r,'cpu_ns_per_ask') for r in rs)/1e3,st.median(F(r,'threads_peak') for r in rs),min(su),max(su),min(cu),max(cu)))
def aa(L,copy,arm,k):
    c,a=get(L,copy,k),get(L,arm,k); return sorted(abs(c[x]/a[x]-1) for x in a)
C=[("pool 4v1",'A3','A1',['pool']),("ring 4v1",'A5','A4',['ring']),("ring v pool 1",'A4','A1',['pool','ring']),("ring v pool 4",'A5','A3',['pool','ring']),("adv v none",'A2','A1',['pool']),("adv v 4slot",'A2','A3',['pool'])]
AA={'pool':('A1aa','A1'),'ring':('A5aa','A5')}
for L in labels:
  for k in ['p50_ns','p99_ns','cpu_ns_per_ask']:
    for name,b,a,paths in C:
        nz=[aa(L,*AA[p],k) for p in paths]
        res_p90=max(n[min(len(n)-1,math.ceil(0.9*len(n))-1)] for n in nz)  # nearest-rank p90
        res_max=max(max(n) for n in nz)
        x,y=get(L,b,k),get(L,a,k); rat=[x[r]/y[r]-1 for r in y]
        med=st.median(rat); sgn=max(sum(v>0 for v in rat),sum(v<0 for v in rat))/len(rat)
        v="RES" if abs(med)>res_p90 and sgn>=0.8 else "tie"
        print(L,k[:4],name,"med %+.1f%% resP90nr %.1f%% resMax %.1f%% signs %.0f%% %s"%(med*100,res_p90*100,res_max*100,sgn*100,v))
