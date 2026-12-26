import csv,sys,statistics as st
rows=list(csv.DictReader(open(sys.argv[1]),delimiter='\t'))
def get(L,a,k): return {r['round']:float(r[k]) for r in rows if r['label']==L and r['arm']==a}
for L in ['s1','s16']:
  for k in ['p50_ns','p99_ns','cpu_ns_per_ask','threads_peak']:
    for c,a in [('A1aa','A1'),('A5aa','A5')]:
      x,y=get(L,c,k),get(L,a,k); r=[x[i]/y[i]-1 for i in sorted(y)]
      print(L,k[:4],c+'/'+a,"med %+.1f%%"%(st.median(r)*100),"pos %d/6"%sum(v>0 for v in r)," ".join("%+.0f"%(v*100) for v in r))
